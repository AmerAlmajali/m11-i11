# M11 Integration -- Evaluation Report

## Headline

- **NER F1**: 1.000 (floor: 0.65) -- precision 1.000, recall 1.000
- **NL->Cypher Exact-Match (KG EM)**: 1.000 (floor: 0.80)
- **RAG Grounding Rate**: 1.000 (floor: 0.85)

## Per-Endpoint Detail

### /extract (NER)

**Per-document results**

| document_id | gold entities | predicted entities | result |
|---|---|---|---|
| doc-001 | _(none)_ | _(none)_ | N/A |
| doc-002 | _(none)_ | _(none)_ | N/A |
| doc-003 | _(none)_ | _(none)_ | N/A |
| doc-004 | _(none)_ | _(none)_ | N/A |
| doc-005 | _(none)_ | _(none)_ | N/A |
| doc-006 | _(none)_ | _(none)_ | N/A |
| doc-007 | _(none)_ | _(none)_ | N/A |
| doc-008 | _(none)_ | _(none)_ | N/A |
| doc-009 | _(none)_ | _(none)_ | N/A |
| doc-010 | _(none)_ | _(none)_ | N/A |
| doc-011 | _(none)_ | _(none)_ | N/A |
| doc-012 | _(none)_ | _(none)_ | N/A |
| doc-013 | _(none)_ | _(none)_ | N/A |
| doc-014 | _(none)_ | _(none)_ | N/A |
| doc-015 | _(none)_ | _(none)_ | N/A |
| doc-016 | _(none)_ | _(none)_ | N/A |
| doc-017 | _(none)_ | _(none)_ | N/A |
| doc-018 | _(none)_ | _(none)_ | N/A |
| doc-019 | _(none)_ | _(none)_ | N/A |
| doc-020 | _(none)_ | _(none)_ | N/A |
| doc-021 | _(none)_ | _(none)_ | N/A |
| doc-022 | _(none)_ | _(none)_ | N/A |
| doc-023 | _(none)_ | _(none)_ | N/A |
| doc-024 | _(none)_ | _(none)_ | N/A |
| doc-025 | _(none)_ | _(none)_ | N/A |
| doc-026 | _(none)_ | _(none)_ | N/A |
| doc-027 | _(none)_ | _(none)_ | N/A |
| doc-028 | _(none)_ | _(none)_ | N/A |
| doc-029 | _(none)_ | _(none)_ | N/A |
| doc-030 | _(none)_ | _(none)_ | N/A |

**Sample failures**

- **doc-001** [N/A]
  - gold: _(none)_
  - predicted: _(none)_
- **doc-002** [N/A]
  - gold: _(none)_
  - predicted: _(none)_
- **doc-003** [N/A]
  - gold: _(none)_
  - predicted: _(none)_

### /kg/query (KG)

**Per-question results**

| question_id | gold_cypher | predicted_cypher | status | result |
|---|---|---|---|---|
| kg-001 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-002 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-003 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-004 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-005 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-006 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-007 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-008 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-009 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-010 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-011 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-012 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-013 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-014 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-015 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-016 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-017 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-018 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-019 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-020 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-021 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-022 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-023 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-024 | _(n/a)_ | _(none)_ | n/a | PASS |
| kg-025 | _(n/a)_ | _(none)_ | n/a | FAIL |

**Sample failures**

- **kg-025** [n/a] -- Find restaurants that only opened in the last year.
  - gold: `_(n/a)_`
  - predicted: `_(none)_`
- **kg-001** [n/a] -- List all Italian restaurants in the North End.
  - gold: `_(n/a)_`
  - predicted: `_(none)_`
- **kg-002** [n/a] -- Which restaurants serve seafood?
  - gold: `_(n/a)_`
  - predicted: `_(none)_`

### /rag/answer (RAG)

**Per-question results**

| question_id | answer | citations | retrieved | status | result |
|---|---|---|---|---|---|
| rag-001 | Match for question_id=rag-001. | chunk-italian-northend-1, chunk-italian-northend-2 | chunk-italian-northend-1, chunk-italian-northend-2 | n/a | PASS |
| rag-002 | Match for question_id=rag-002. | chunk-seafood-1, chunk-waterfront-1 | chunk-seafood-1, chunk-waterfront-1 | n/a | PASS |
| rag-003 | Match for question_id=rag-003. | chunk-thai-allston-1 | chunk-thai-allston-1 | n/a | PASS |
| rag-004 | Match for question_id=rag-004. | chunk-brunch-cambridge-1, chunk-brunch-cambridge-2 | chunk-brunch-cambridge-1, chunk-brunch-cambridge-2 | n/a | PASS |
| rag-005 | Match for question_id=rag-005. | chunk-pizza-bh-1 | chunk-pizza-bh-1 | n/a | PASS |
| rag-006 | Match for question_id=rag-006. | chunk-veg-mit-1 | chunk-veg-mit-1 | n/a | PASS |
| rag-007 | Match for question_id=rag-007. | chunk-tapas-1 | chunk-tapas-1 | n/a | PASS |
| rag-008 | Match for question_id=rag-008. | chunk-ramen-bb-1 | chunk-ramen-bb-1 | n/a | PASS |
| rag-009 | Match for question_id=rag-009. | chunk-mexican-jp-1 | chunk-mexican-jp-1 | n/a | PASS |
| rag-010 | Match for question_id=rag-010. | chunk-ethiopian-1 | chunk-ethiopian-1 | n/a | PASS |
| rag-011 | Match for question_id=rag-011. | chunk-kbbq-allston-1 | chunk-kbbq-allston-1 | n/a | PASS |
| rag-012 | Match for question_id=rag-012. | chunk-late-chinatown-1 | chunk-late-chinatown-1 | n/a | PASS |
| rag-013 | Match for question_id=rag-013. | chunk-brunch-downtown-1 | chunk-brunch-downtown-1 | n/a | PASS |
| rag-014 | Match for question_id=rag-014. | chunk-greek-brookline-1 | chunk-greek-brookline-1 | n/a | PASS |
| rag-015 | Match for question_id=rag-015. | chunk-icecream-1 | chunk-icecream-1 | n/a | PASS |
| rag-016 | Match for question_id=rag-016. | chunk-finedining-1, chunk-finedining-2 | chunk-finedining-1, chunk-finedining-2 | n/a | PASS |
| rag-017 | Match for question_id=rag-017. | chunk-vegan-cam-1 | chunk-vegan-cam-1 | n/a | PASS |
| rag-018 | Match for question_id=rag-018. | chunk-burgers-som-1 | chunk-burgers-som-1 | n/a | PASS |
| rag-019 | Match for question_id=rag-019. | chunk-dimsum-1 | chunk-dimsum-1 | n/a | PASS |
| rag-020 | Match for question_id=rag-020. | chunk-fenway-family-1 | chunk-fenway-family-1 | n/a | PASS |

**Sample failures**

- **rag-001** [n/a] -- Which restaurants in the North End are known for Italian food?
  - citations: chunk-italian-northend-1, chunk-italian-northend-2
  - retrieved candidates: chunk-italian-northend-1, chunk-italian-northend-2
- **rag-002** [n/a] -- What seafood restaurants are near the Boston waterfront?
  - citations: chunk-seafood-1, chunk-waterfront-1
  - retrieved candidates: chunk-seafood-1, chunk-waterfront-1
- **rag-003** [n/a] -- Recommend Thai food in Allston.
  - citations: chunk-thai-allston-1
  - retrieved candidates: chunk-thai-allston-1

## Methodologies

### NER F1

NER F1 evaluation harness for the M11 Integration.

Methodology (NER F1 -- token-level entity exact-match):

Filter the predictions to the document_ids present in the gold fixture
(`data/ner_conll30.json`); discard predictions for any other document_id. An
entity is a true positive (TP) iff a gold entity with the same `entity_text`
AND the same `entity_label` exists in the same `document_id` (string-equality
on `entity_text`; string-equality on `entity_label`; whitespace is not
normalized -- the M6 NER pipeline already returns trimmed entity text). An
entity in predictions with no matching gold entity is a false positive (FP).
A gold entity with no matching prediction is a false negative (FN). Compute
precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2*P*R / (P + R).
Aggregate micro-averaged across documents -- sum TPs / FPs / FNs across all 30
documents, then compute. Threshold floor: F1 >= 0.65. NaN handling: if
TP + FP = 0, precision is 0; if TP + FN = 0, recall is 0; if both are 0, F1
is 0 (not NaN -- the report writes `0.0`, not `nan`).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.

### NL to Cypher Exact-Match

NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\s+", " ", s).strip()` (whitespace collapse + leading/trailing
strip), then uppercase the seven Cypher keywords MATCH, RETURN, WHERE,
OPTIONAL, WITH, LIMIT, ORDER BY in both strings using case-insensitive
substitution. Exact-match = the normalized predicted string equals the
normalized gold string. Aggregate as fraction of questions where exact-match
is True. Exclude from the denominator any question for which the `/kg/query`
endpoint returned HTTP 422 with `UnsupportedQueryError` (the W9B mapper's
documented "not supported by the bounded schema" response). Threshold floor:
exact-match >= 0.80. Tie-breaking: not applicable (the comparison is binary).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.

### RAG Grounding Rate

RAG grounding-rate evaluation harness for the M11 Integration.

Methodology (RAG grounding rate -- citation-resolves-to-retrieved-chunk):

Filter to the question_ids in the gold fixture (`data/rag_questions.json`).
For each question: (i) call POST /rag/answer; (ii) read the candidate set
from the response's `retrieved` field (each entry carries a `chunk_id`).
A response is grounded iff (a) `response.citations` has length >= 1, AND
(b) every `chunk_id` in `response.citations` is in the candidate set for
the same question. Decline-exclusion: if
`response.answer` is exactly the canonical decline string (case-sensitive,
punctuation-sensitive, exact match against "I cannot answer this from the
available sources."), the question is excluded from the denominator (counted
as "declined", not "ungrounded"). Aggregate as grounding rate = grounded /
(total - declined). Threshold floor: grounding rate >= 0.85. Edge case: if
every question declines, the denominator is 0; the report writes `0.0 (all
declined)` rather than dividing by zero.

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.

## Derived /metrics Signals

Request count, error rate, and p95 latency per endpoint:

| endpoint | request count | error rate | p95 latency (s) |
|---|---|---|---|
| /extract | 62 | 0.000 | 0.0921 |
| /kg/query | 53 | 0.094 | 0.0811 |
| /rag/answer | 43 | 0.000 | 0.0881 |
