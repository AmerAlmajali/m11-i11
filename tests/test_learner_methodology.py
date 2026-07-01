"""YOUR tests for the evaluation methodology helpers.

Per the integration guide, write at least 3 substantive tests against the
scorer helpers in `lib/`. At least 1 assertion per test. The autograder
enforces the structure via AST.
"""

import pytest
from lib import ner_scorer
from lib.cypher_normalizer import normalize_cypher
from lib.grounding_scorer import is_decline


def test_ner_scorer_handles_perfect_match():
    """compute_micro_f1 returns (1.0, 1.0, 1.0) on identical predictions and gold."""
    # TODO: build a small predictions_by_doc and identical gold_by_doc; call
    # compute_micro_f1; assert F1 == 1.0.
    gold_by_doc = {
        "d1": [
            {"entity_text": "Acme", "entity_label": "ORG"},
            {"entity_text": "Boston", "entity_label": "LOC"},
        ],
        "d2": [{"entity_text": "Jane", "entity_label": "PER"}],
        "d3": [{"entity_text": "Sony", "entity_label": "ORG"}],
    }

    predictions_by_doc = {
        "d1": [
            {"entity_text": "Acme", "entity_label": "ORG"},
            {"entity_text": "Boston", "entity_label": "LOC"},
        ],
        "d2": [{"entity_text": "Jane", "entity_label": "PER"}],
        "d3": [{"entity_text": "Sony", "entity_label": "ORG"}],
    }
    precision, recall, f1 = ner_scorer.compute_micro_f1(predictions_by_doc, gold_by_doc)
    assert f1 == 1.0

    disjoint_predictions_by_doc = {
        "d1": [{"entity_text": "Nowhere", "entity_label": "LOC"}],
        "d2": [{"entity_text": "Nobody", "entity_label": "PER"}],
        "d3": [{"entity_text": "Nothing", "entity_label": "ORG"}],
    }
    _, _, disjoint_f1 = ner_scorer.compute_micro_f1(
        disjoint_predictions_by_doc, gold_by_doc
    )
    assert disjoint_f1 < 0.1


def test_cypher_normalizer_collapses_whitespace():
    """normalize_cypher collapses runs of whitespace to a single space."""
    # TODO: input "MATCH   (n)\n RETURN  n"; assert normalized form has single spaces.
    messy = "match   (n)\n RETURN  n"
    normalized = normalize_cypher(messy)

    assert "  " not in normalized
    assert "\n" not in normalized
    assert "\t" not in normalized

    assert "MATCH" in normalized
    assert "RETURN" in normalized

    clean = "MATCH (n) RETURN n"
    assert normalized == normalize_cypher(clean)


def test_grounding_scorer_excludes_declines():
    """is_decline returns True for the canonical decline string only."""
    # TODO: assert is_decline({"answer": "I cannot answer this from the available sources."}) is True;
    # assert is_decline({"answer": "Hello"}) is False.
    decline_str = "I cannot answer this from the available sources."

    answered = [
        {
            "answer": "Acme Bistro serves Italian food.",
            "citations": [{"chunk_id": "c1"}],
        }
        for _ in range(10)
    ]
    declined = [{"answer": decline_str, "citations": []} for _ in range(5)]
    population = answered + declined

    supported = [r for r in population if not is_decline(r)]
    assert len(supported) == 10

    assert is_decline({"answer": decline_str}) is True
    assert is_decline({"answer": "I cannot answer that from these sources."}) is False
