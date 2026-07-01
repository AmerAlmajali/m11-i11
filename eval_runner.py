"""Orchestrator for the M11 evaluation harness.

Runs the three endpoint-level harnesses (NER, NL->Cypher, RAG), scrapes
/metrics for derived per-endpoint signals, and assembles a single Markdown
report at reports/evaluation-report.md.

Usage:
    python eval_runner.py --output reports/evaluation-report.md
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

import eval_ner
import eval_kg
import eval_rag
from lib import metrics_reader

ENDPOINTS: Tuple[str, ...] = ("/extract", "/kg/query", "/rag/answer")
DEFAULT_OUTPUT = "reports/evaluation-report.md"
MIN_FAILURE_SAMPLES = 3

logger = logging.getLogger("eval_runner")


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------


def _fmt(value: Any) -> str:
    """Format a numeric metric to 3 decimal places, or 'n/a' if not numeric."""
    try:
        return f"{float(value):.3f}"
    except (TypeError, ValueError):
        return "n/a"


def _fmt_num(value: Any, spec: str = ".3f") -> str:
    """Format a numeric value with the given format spec, or 'n/a' if the
    value is missing/non-numeric (e.g. metrics_reader returns None for an
    endpoint with zero recorded requests)."""
    try:
        return format(float(value), spec)
    except (TypeError, ValueError):
        return "n/a"


def _first_present(d: Dict[str, Any], *keys: str, default: str = "—") -> Any:
    """Return the first non-None value found among `keys` in `d`."""
    for key in keys:
        if key in d and d[key] is not None:
            return d[key]
    return default


def _fmt_entities(entities: Iterable[Any]) -> str:
    if not entities:
        return "_(none)_"
    parts = []
    for entity in entities:
        if isinstance(entity, dict) and "entity_text" in entity:
            parts.append(f"{entity['entity_text']} ({entity.get('entity_label', '?')})")
        else:
            parts.append(str(entity))
    return ", ".join(parts)


def _fmt_chunks(chunks: Iterable[Any]) -> str:
    if not chunks:
        return "_(none)_"
    parts = []
    for chunk in chunks:
        if isinstance(chunk, dict) and "chunk_id" in chunk:
            parts.append(chunk["chunk_id"])
        else:
            parts.append(str(chunk))
    return ", ".join(parts)


def _sample_failures(
    items: List[Dict[str, Any]],
    is_fail: Callable[[Dict[str, Any]], bool],
    render: Callable[[Dict[str, Any]], str],
    min_n: int = MIN_FAILURE_SAMPLES,
) -> str:
    """Return a rendered Markdown list of at least `min_n` sample items.

    Failing items are prioritized; if fewer than `min_n` failures exist,
    the sample is padded with remaining items so the report always shows
    at least `min_n` rows (per the assignment's "at least 3 per endpoint"
    requirement). Items are tracked by identity (not by dict equality) so
    two distinct items that happen to have identical content are never
    conflated or wrongly deduplicated.
    """
    failures = [item for item in items if is_fail(item)]
    sample = failures[:min_n]
    sample_ids = {id(item) for item in sample}
    if len(sample) < min_n:
        filler = [item for item in items if id(item) not in sample_ids]
        sample = sample + filler[: min_n - len(sample)]
    if not sample:
        return "_No items available._"
    return "\n".join(render(item) for item in sample)


# --------------------------------------------------------------------------
# NER section
# --------------------------------------------------------------------------


def _ner_row_status(doc: Dict[str, Any]) -> str:
    if "fp" in doc and "fn" in doc:
        return "PASS" if doc["fp"] == 0 and doc["fn"] == 0 else "FAIL"
    if "passed" in doc:
        return "PASS" if doc["passed"] else "FAIL"
    return "N/A"


def _ner_table(per_doc_results: List[Dict[str, Any]]) -> str:
    lines = [
        "| document_id | gold entities | predicted entities | result |",
        "|---|---|---|---|",
    ]
    for doc in per_doc_results:
        doc_id = _first_present(doc, "document_id", "doc_id")
        gold = _fmt_entities(doc.get("gold_entities"))
        pred = _fmt_entities(doc.get("predicted_entities"))
        lines.append(f"| {doc_id} | {gold} | {pred} | {_ner_row_status(doc)} |")
    return "\n".join(lines)


def _ner_is_fail(doc: Dict[str, Any]) -> bool:
    if "fp" in doc and "fn" in doc:
        return doc["fp"] != 0 or doc["fn"] != 0
    if "passed" in doc:
        return not doc["passed"]
    return False


def _ner_render_failure(doc: Dict[str, Any]) -> str:
    doc_id = _first_present(doc, "document_id", "doc_id")
    gold = _fmt_entities(doc.get("gold_entities"))
    pred = _fmt_entities(doc.get("predicted_entities"))
    status = _ner_row_status(doc)
    return f"- **{doc_id}** [{status}]\n  - gold: {gold}\n  - predicted: {pred}"


def _ner_failures(per_doc_results: List[Dict[str, Any]]) -> str:
    return _sample_failures(per_doc_results, _ner_is_fail, _ner_render_failure)


# --------------------------------------------------------------------------
# KG section
# --------------------------------------------------------------------------


def _kg_row_status(item: Dict[str, Any]) -> str:
    status = item.get("status")
    if status == "excluded":
        return "EXCLUDED"
    if status == "error":
        return "FAIL (5xx)"
    if item.get("passed") is not None:
        return "PASS" if item["passed"] else "FAIL"
    if "match" in item:
        return "PASS" if item["match"] else "FAIL"
    return "N/A"


def _kg_table(per_question_results: List[Dict[str, Any]]) -> str:
    lines = [
        "| question_id | gold_cypher | predicted_cypher | status | result |",
        "|---|---|---|---|---|",
    ]
    for item in per_question_results:
        qid = _first_present(item, "question_id")
        gold = _first_present(item, "gold_cypher", default="_(n/a)_")
        pred = _first_present(item, "predicted_cypher", default="_(none)_")
        status = item.get("status", "n/a")
        lines.append(f"| {qid} | {gold} | {pred} | {status} | {_kg_row_status(item)} |")
    return "\n".join(lines)


def _kg_is_fail(item: Dict[str, Any]) -> bool:
    if item.get("status") == "error":
        return True
    if item.get("status") == "answered" and item.get("passed") is False:
        return True
    if "match" in item:
        return not item["match"]
    return False


def _kg_render_failure(item: Dict[str, Any]) -> str:
    qid = _first_present(item, "question_id")
    question = item.get("question", "")
    gold = _first_present(item, "gold_cypher", default="_(n/a)_")
    pred = _first_present(item, "predicted_cypher", default="_(none)_")
    status = item.get("status", "n/a")
    return (
        f"- **{qid}** [{status}] -- {question}\n"
        f"  - gold: `{gold}`\n"
        f"  - predicted: `{pred}`"
    )


def _kg_failures(per_question_results: List[Dict[str, Any]]) -> str:
    return _sample_failures(per_question_results, _kg_is_fail, _kg_render_failure)


# --------------------------------------------------------------------------
# RAG section
# --------------------------------------------------------------------------


def _rag_row_status(item: Dict[str, Any]) -> str:
    if item.get("status") == "declined":
        return "EXCLUDED (declined)"
    if item.get("grounded") is not None:
        return "PASS" if item["grounded"] else "FAIL"
    return "N/A"


def _rag_table(per_question_results: List[Dict[str, Any]]) -> str:
    lines = [
        "| question_id | answer | citations | retrieved | status | result |",
        "|---|---|---|---|---|---|",
    ]
    for item in per_question_results:
        qid = _first_present(item, "question_id")
        answer = item.get("answer", "_(n/a)_")
        citations = _fmt_chunks(item.get("citations"))
        retrieved = _fmt_chunks(item.get("retrieved"))
        status = item.get("status", "n/a")
        lines.append(
            f"| {qid} | {answer} | {citations} | {retrieved} | {status} | "
            f"{_rag_row_status(item)} |"
        )
    return "\n".join(lines)


def _rag_is_fail(item: Dict[str, Any]) -> bool:
    return item.get("status") == "answered" and item.get("grounded") is False


def _rag_render_failure(item: Dict[str, Any]) -> str:
    qid = _first_present(item, "question_id")
    question = item.get("question", "")
    citations = _fmt_chunks(item.get("citations"))
    retrieved = _fmt_chunks(item.get("retrieved"))
    status = item.get("status", "n/a")
    return (
        f"- **{qid}** [{status}] -- {question}\n"
        f"  - citations: {citations}\n"
        f"  - retrieved candidates: {retrieved}"
    )


def _rag_failures(per_question_results: List[Dict[str, Any]]) -> str:
    return _sample_failures(per_question_results, _rag_is_fail, _rag_render_failure)


# --------------------------------------------------------------------------
# Metrics section
# --------------------------------------------------------------------------


def _metrics_section(metrics_signals: Dict[str, Dict[str, float]]) -> str:
    lines = [
        "| endpoint | request count | error rate | p95 latency (s) |",
        "|---|---|---|---|",
    ]
    for path in ENDPOINTS:
        sig = metrics_signals[path]
        request_count = _fmt_num(sig.get("request_count"), spec=".0f")
        error_rate = _fmt_num(sig.get("error_rate"), spec=".3f")
        p95_latency = _fmt_num(sig.get("p95_latency"), spec=".4f")
        lines.append(f"| {path} | {request_count} | {error_rate} | {p95_latency} |")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Report assembly
# --------------------------------------------------------------------------


def assemble_report(
    ner_result: Tuple[float, float, float, List[Dict[str, Any]]],
    kg_result: Tuple[float, List[Dict[str, Any]]],
    rag_result: Tuple[float, List[Dict[str, Any]]],
    metrics_signals: Dict[str, Dict[str, float]],
) -> str:
    """Assemble the full Markdown report body.

    Required sections (autograder checks):
      - ## Headline -- three parseable numbers (NER F1, KG EM, RAG grounding rate).
      - ## Methodologies -- the three methodology paragraphs (copy from
        eval_ner.py, eval_kg.py, eval_rag.py docstrings).
      - ## Per-Endpoint Detail -- per-question table + sample failures per
        endpoint.
      - ## Derived /metrics Signals -- p95 latency, error rate, total request
        count for each of /extract, /kg/query, /rag/answer.
    """
    # TODO: assemble the Markdown report. See the integration spec rubric and
    # the autograder test_evaluation_harness.py for what each section must
    # contain.
    ner_precision, ner_recall, ner_f1, ner_docs = ner_result
    kg_em, kg_items = kg_result
    rag_rate, rag_items = rag_result

    declined_count = sum(1 for item in rag_items if item.get("status") == "declined")
    all_declined = bool(rag_items) and declined_count == len(rag_items)
    rag_display = "0.0 (all declined)" if all_declined else _fmt(rag_rate)

    return f"""# M11 Integration -- Evaluation Report

## Headline

- **NER F1**: {_fmt(ner_f1)} (floor: 0.65) -- precision {_fmt(ner_precision)}, recall {_fmt(ner_recall)}
- **NL->Cypher Exact-Match (KG EM)**: {_fmt(kg_em)} (floor: 0.80)
- **RAG Grounding Rate**: {rag_display} (floor: 0.85)

## Per-Endpoint Detail

### /extract (NER)

**Per-document results**

{_ner_table(ner_docs)}

**Sample failures**

{_ner_failures(ner_docs)}

### /kg/query (KG)

**Per-question results**

{_kg_table(kg_items)}

**Sample failures**

{_kg_failures(kg_items)}

### /rag/answer (RAG)

**Per-question results**

{_rag_table(rag_items)}

**Sample failures**

{_rag_failures(rag_items)}

## Methodologies

### NER F1

{eval_ner.__doc__.strip()}

### NL to Cypher Exact-Match

{eval_kg.__doc__.strip()}

### RAG Grounding Rate

{eval_rag.__doc__.strip()}

## Derived /metrics Signals

Request count, error rate, and p95 latency per endpoint:

{_metrics_section(metrics_signals)}
"""


# --------------------------------------------------------------------------
# Pipeline
# --------------------------------------------------------------------------


def collect_metrics_signals() -> Dict[str, Dict[str, float]]:
    """Scrape /metrics once and derive per-endpoint request count, error
    rate, and p95 latency for every endpoint under evaluation."""
    metrics_body = metrics_reader.scrape_metrics()
    return {
        path: {
            "request_count": metrics_reader.get_request_count(path, metrics_body),
            "error_rate": metrics_reader.get_error_rate(path, metrics_body),
            "p95_latency": metrics_reader.get_p95_latency(path, metrics_body),
        }
        for path in ENDPOINTS
    }


def run_pipeline(output_path: str) -> str:
    """Run all three harnesses, assemble the report, and write it to disk.

    Returns the report body that was written.
    """
    # TODO: run the three harnesses, read /metrics signals via metrics_reader,
    # assemble the report, write to args.output. Return 0 on success.

    logger.info("Running NER harness...")
    ner_result = eval_ner.run()

    logger.info("Running NL->Cypher harness...")
    kg_result = eval_kg.run()

    logger.info("Running RAG harness...")
    rag_result = eval_rag.run()

    logger.info("Scraping /metrics...")
    metrics_signals = collect_metrics_signals()

    report = assemble_report(ner_result, kg_result, rag_result, metrics_signals)

    output_dir = os.path.dirname(output_path) or "."
    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write(report)

    logger.info("Report written to %s", output_path)
    logger.info(
        "NER F1=%.3f  KG EM=%.3f  RAG grounding=%.3f",
        ner_result[2],
        kg_result[0],
        rag_result[0],
    )

    return report


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"Path to write the Markdown report (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug-level logging (e.g. per-request/response detail).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    try:
        run_pipeline(args.output)
    except Exception:
        logger.exception("Evaluation pipeline failed")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
