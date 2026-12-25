# Project Plan

## Group

- Pelin Özdemir — dataset, answer algorithm, automatic scorer, and related work.
- **TBD:** second group member's full name — model access, experiment execution, and result analysis.

## Project

- Selected project: Project 1 — Spatial Reasoning (LLM).
- Working title: **The Negation Trap: The Effect of Contrastive Negation on Spatial Reasoning in Large Language Models**.
- Status: pre-experiment plan. Exact model choices and pilot approval must be recorded before freezing the full test set.

## Research question

Does adding a negated opposite-direction phrase to an otherwise equivalent spatial reasoning problem change the answer accuracy of language models, and does the effect differ between Turkish and English?

Hypothesis: the additional opposite-direction word may distract a model, causing some previously correct answers to become incorrect. This is a prediction, not a result.

## Base problem

Each case contains four distinct named points, three consecutive one-cell spatial relations, and a query about the last point relative to the first. Coordinates are stored implicitly by these relations; east is positive x, north is positive y.

Example structured case:

```json
{
  "case_id": "example",
  "relations": [
    {"subject": "B", "reference": "A", "direction": "N"},
    {"subject": "C", "reference": "B", "direction": "E"},
    {"subject": "D", "reference": "C", "direction": "S"}
  ],
  "query": {"subject": "D", "reference": "A"}
}
```

Starting at A = (0,0), B = (0,1), C = (1,1), and D = (1,0). The correct answer is East (E). If the second relation's negated opposite direction were wrongly treated as true, D would be at (-1,0), producing a diagnostic trap answer of West (W).

## Compared conditions

| Condition | What changes? | What stays the same? |
|---|---|---|
| `tr_normal` | Standard Turkish affirmative wording. | Same base case, relations, query, answer, and response format. |
| `tr_negation` | The second relation contains the negated opposite direction before the true direction. | Same Turkish language, other relations, query, geometry, answer, and setting as `tr_normal`. |
| `en_normal` | Equivalent English affirmative wording. | Same geometry, relation order, query, answer, and response format as `tr_normal`. |
| `en_negation` | The second relation contains the negated opposite direction before the true direction. | Same English language, other relations, query, geometry, answer, and setting as `en_normal`. |

The main comparisons are normal vs. negation **within each language and model**. Turkish–English differences in the size of that effect are secondary. The manipulation changes wording and sentence length together; this is a test of the specified contrastive construction, not an isolated test of logical negation.

## Models and settings

| Model and exact version | Type | Access method |
|---|---|---|
| TBD by experiment partner before pilot | Turkish-adapted LLM | TBD (provider / local runtime) |
| TBD by experiment partner before pilot | Multilingual LLM | TBD (provider / local runtime) |

For each model, record the exact identifier/version, access method, run date, prompt template, temperature (prefer 0 where supported), token limit, and any other decoding settings. Use independent requests or fresh conversation contexts and the same fixed settings for all four conditions of a model. Never disclose answer keys or trap labels to the model. Do not alter settings after the pilot unless the plan and pilot are repeated before the official run.

## Test set and scoring

- Pilot: 8 separate base cases (one per correct direction); 32 prompt variants and 64 planned model responses. Use to check translations, answer calculation, scoring, access, settings, and cost. Pilot cases must not appear in the full set.
- Full experiment: 56 unique base cases (seven per correct direction); four variants each, 224 prompts, and 448 planned model responses across two models.
- Eight possible correct labels: N, NE, E, SE, S, SW, W, NW. Exact Turkish and English label mappings are used by the code.
- Each relation is one grid step. The coordinate-based solver traverses the relations, rejects inconsistent or invalid geometry, and computes the queried displacement. Valid final offsets are cardinal (one component zero) or diagonal (equal absolute components), never overlap.
- To enable a precise diagnostic, each generated case has a second relation whose opposite direction, if followed instead of the actual direction, yields a valid, different answer. The diagnostic trap label is computed by the same solver after replacing this relation. This selection restricts generalization to these diagnostic-valid cases.
- Both language versions are generated from the same structured case and checked for matching entity order, directions, query, and expected answer; students also inspect bilingual pilot examples for grammatical and semantic equivalence.
- Scorer: exact full-label match in the response language after Unicode NFC, surrounding whitespace removal, language-aware case normalization (including Turkish dotted/dotless I), and removal of one optional final period. Only the listed canonical words are accepted, not direction codes, ASCII Turkish substitutes, spaced or hyphenated variants, translations, or explanations. Verify that the selected models follow this format in the pilot. Missing or unscorable responses are counted separately and remain incorrect in the accuracy denominator. Never match a direction merely as a substring, and never manually repair model responses.
- Preserve raw outputs for every scheduled case. Record the seed (default 42), code version, case identifiers, and final dataset hashes; freeze prompts and settings following pilot verification. Do not remove cases because of model performance.
- Report correct/total, accuracy, and missing/invalid counts separately for each group. Pair results by case ID and compare cases that change from correct to incorrect or vice versa. For valid incorrect negation responses, also count matches to the diagnostic trap answer; such matches are consistent with a distraction hypothesis but cannot prove the model's reasoning process.
- Verify that the final case-label distribution is 7/56 for every direction.

## Planned result table (leave blank until experiment)

| Exact model | Condition | Correct / 56 | Accuracy (%) | Missing | Invalid | Trap-aligned incorrect |
|---|---|---:|---:|---:|---:|---:|
| Model 1 (TBD) | tr_normal | — | — | — | — | — |
| Model 1 (TBD) | tr_negation | — | — | — | — | — |
| Model 1 (TBD) | en_normal | — | — | — | — | — |
| Model 1 (TBD) | en_negation | — | — | — | — | — |
| Model 2 (TBD) | tr_normal | — | — | — | — | — |
| Model 2 (TBD) | tr_negation | — | — | — | — | — |
| Model 2 (TBD) | en_normal | — | — | — | — | — |
| Model 2 (TBD) | en_negation | — | — | — | — | — |

Trap alignment is most relevant for the negation conditions; the partner may also report the corresponding normal-condition rate as a reference.

Paired result summary (for each model and language): both correct, normal correct / negation incorrect, normal incorrect / negation correct, both incorrect; all cells initially empty.

## One complete example (same case in every condition)

**tr_normal**

```text
B noktası, A noktasının bir kare kuzeyindedir.
C noktası, B noktasının bir kare doğusundadır.
D noktası, C noktasının bir kare güneyindedir.
D noktası, A noktasının hangi yönündedir?
Yalnızca şu yönlerden birini yaz: kuzey, kuzeydoğu, doğu, güneydoğu, güney, güneybatı, batı, kuzeybatı.
```

**tr_negation**

```text
B noktası, A noktasının bir kare kuzeyindedir.
C noktası, B noktasının bir kare batısında değil, bir kare doğusundadır.
D noktası, C noktasının bir kare güneyindedir.
D noktası, A noktasının hangi yönündedir?
Yalnızca şu yönlerden birini yaz: kuzey, kuzeydoğu, doğu, güneydoğu, güney, güneybatı, batı, kuzeybatı.
```

**en_normal**

```text
Point B is one square north of point A.
Point C is one square east of point B.
Point D is one square south of point C.
In which direction is point D from point A?
Respond with exactly one of these directions: north, northeast, east, southeast, south, southwest, west, northwest.
```

**en_negation**

```text
Point B is one square north of point A.
Point C is not one square west of point B; it is one square east of point B.
Point D is one square south of point C.
In which direction is point D from point A?
Respond with exactly one of these directions: north, northeast, east, southeast, south, southwest, west, northwest.
```

- Correct answer: **doğu / east**.
- Diagnostic trap answer: batı / west.

## References for the project design

- Shi, Z., Zhang, Q., & Lipani, A. (2022). *StepGame: A New Benchmark for Robust Multi-Hop Spatial Reasoning in Texts.* AAAI. https://arxiv.org/abs/2204.08292
- Truong, T. H., Baldwin, T., Verspoor, K., & Cohn, T. (2023). *Language models are not naysayers: An analysis of language models on negation benchmarks.* https://arxiv.org/abs/2306.08189
- Vrabcová, T., Kadlčík, M., Sojka, P., Štefánik, M., & Spiegel, M. (2025). *Negation: A Pink Elephant in the Large Language Models' Room?* https://arxiv.org/abs/2503.22395
