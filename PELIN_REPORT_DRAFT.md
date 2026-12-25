# Pelin's Report Sections — Draft for README Integration

This is an experimental-method draft, not the final report. The teammate is responsible for exact model settings, the pilot and full model runs, measured results, and the final error analysis. Replace planned counts with verified counts after the final dataset is frozen.

## Related Work

Spatial reasoning involves combining directional relations to infer positions not explicitly given in text. StepGame introduced a benchmark for multi-step directional reasoning that challenges models with more varied expressions and irrelevant or redundant information [1]. It motivates our use of structured, automatically checkable spatial problems.

Negation is a separate linguistic reasoning challenge. Truong et al. found shortcomings in several language models' handling of negation, including reasoning errors and insensitivity to negative wording [2]. More recently, Vrabcová et al. used paired multilingual textual-entailment datasets and reported that negation performance depended on language and premise characteristics [3]. These findings motivate our Turkish–English experiment; neither paper establishes what will happen with our particular spatial prompts or model choices.

Our experiment combines multi-step spatial inference with a truth-preserving contrastive construction (e.g., “not west, but east”). The goal is to test differences between matched question variants, not to claim that this general research problem has never been studied.

## Dataset and Answer Algorithm

The planned full dataset comprises 56 unique base cases, distributed equally across eight direction labels (seven cases per label). A separate eight-case pilot contains one case per label and is excluded from the final evaluation. Every base case uses four distinct named points, three one-cell spatial relations, and one direction query. The same structured geometry, relation order, query, and correct answer are used to generate equivalent Turkish and English prompts under two conditions: ordinary affirmative wording and contrastive negation.

We represent direction as an integer coordinate displacement on a two-dimensional grid, with the x-axis increasing eastward and the y-axis increasing northward.

| Direction | Code | Vector |
|---|---|---|
| North | N | (0, 1) |
| Northeast | NE | (1, 1) |
| East | E | (1, 0) |
| Southeast | SE | (1, -1) |
| South | S | (0, -1) |
| Southwest | SW | (-1, -1) |
| West | W | (-1, 0) |
| Northwest | NW | (-1, 1) |

Each relation determines one point's displacement relative to another. The solver assigns an arbitrary origin to a reference point, propagates known displacements along the relation graph, and checks consistency. The answer is obtained by subtracting the reference coordinates from the subject coordinates of the query. Only non-overlapping cases with exactly cardinal or diagonal final displacement are accepted. The answer key is computed by deterministic rules, without querying a language model.

The negation condition replaces the middle relation's affirmative phrase with an equivalent contrastive phrase that denies the opposite direction while stating the actual direction. All other facts remain unchanged. For diagnostic purposes, the generator also recalculates the answer after substituting the opposite direction in the middle relation. Candidate cases are restricted to ones where this substitution gives a different, valid direction. This supplies a predefined, incorrect trap label; the label is never shown to the evaluated model.

There are four prompt variants per base case, giving 224 planned prompts in the full dataset and 448 expected model responses across two models. The case identifier connects all versions. The structured base cases and prompt versions are kept together in the repository with the random seed and generation instructions, allowing recreation and independent answer checking.

## Answer Scoring

The model must output one direction label in the language of the prompt. The scorer normalizes superficial formatting differences using predetermined rules (Unicode NFC, trim surrounding whitespace, language-aware case normalization including Turkish dotted/dotless I, and removal of one optional final period). It maps an entire response to a canonical direction code only when the whole normalized label matches a supported directional word, not when a word merely occurs inside a longer label. Direction codes, ASCII Turkish substitutes, translations, spaced or hyphenated alternatives, and explanatory answers are not accepted.

A response matching the expected canonical direction receives a score of 1; other responses receive a score of 0. Missing or invalid answers are distinguished in the stored results but stay in the accuracy denominator. All raw responses are retained without manual correction.

For each model and condition, the reported accuracy is:

`accuracy = 100 × (correct answers / total scheduled cases)`

The partner's analysis should compare each base case across the paired normal and negation conditions in the same language. In addition to accuracy differences and invalid/missing counts, it should report correct-to-incorrect and incorrect-to-correct transitions and count valid wrong responses that match the precomputed trap label. A match to the trap label is consistent with, but not proof of, following the negated direction.

## Limitations

- The synthetic dataset uses a fixed A–B–C–D chain, always querying D relative to A, and a restricted direction vocabulary; outcomes may not generalize to natural, longer, or more complex spatial descriptions.
- The contrastive construction increases sentence length and introduces another directional word together with negation. Any observed change belongs to this specific construction, not to logical negation in isolation.
- Cases are deliberately filtered for a valid distinct trap result, creating a diagnostic-selected sample rather than an unrestricted sample of spatial problems.
- The models are tested in only Turkish and English; selecting two specific models cannot establish a general advantage for a language or model family.
- Exact-label scoring improves reproducibility but can penalize correctly reasoned answers that fail to follow the requested answer format.
- Trap-aligned mistakes do not reveal internal model mechanisms.

## AI Assistance Disclosure

ChatGPT and its task-specific subagents were used to assist with literature discovery, drafting the project plan, designing and implementing the dataset generator and deterministic solver/scorer, and checking the implementation. The group should review and verify the generated code, sources, dataset, and final claims before submission, and update this disclosure if additional AI assistance is used. The answer key is generated using ordinary rule-based Python code; the model evaluation has not yet been conducted.

## References

1. Shi, Z., Zhang, Q., & Lipani, A. (2022). *StepGame: A New Benchmark for Robust Multi-Hop Spatial Reasoning in Texts.* AAAI. https://arxiv.org/abs/2204.08292
2. Truong, T. H., Baldwin, T., Verspoor, K., & Cohn, T. (2023). *Language models are not naysayers: An analysis of language models on negation benchmarks.* https://arxiv.org/abs/2306.08189
3. Vrabcová, T., Kadlčík, M., Sojka, P., Štefánik, M., & Spiegel, M. (2025). *Negation: A Pink Elephant in the Large Language Models' Room?* https://arxiv.org/abs/2503.22395
