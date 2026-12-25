# The Negation Trap: The Effect of Contrastive Negation on Spatial Reasoning in Large Language Models

**Authors:** Ayşe Tuğba Peköz and Pelin Özdemir

**Video Presentation:** Pending

## 1. Abstract

This study investigates the effect of contrastive negation on the spatial reasoning performance of large language models (LLMs) in Turkish and English. A balanced synthetic dataset containing 56 unique spatial reasoning cases was constructed using a deterministic rule-based approach. Each case was represented under four experimental conditions: Turkish normal, Turkish negation, English normal, and English negation.

Two language models, Qwen2.5-7B-Instruct and Trendyol-LLM-7B-chat-v4.1.0, were evaluated using 224 prompts per model, producing 448 responses. An additional eight-case pilot dataset was used to establish the experimental configuration before the final evaluation.

The overall accuracy was 33.48% for Qwen and 21.43% for Trendyol. Contrastive negation increased accuracy in both Turkish conditions and in the English Trendyol condition, while slightly decreasing English Qwen accuracy. These findings indicate that contrastive negation does not consistently reduce spatial reasoning accuracy. The observed effects depend on the evaluated model, language, and prompt construction.

## 2. Introduction and Research Question

Spatial reasoning requires combining directional relationships to infer the relative positions of objects. Although large language models can process natural language descriptions, their ability to consistently combine spatial relationships and interpret negation remains an important research question.

This project investigates whether adding a negated opposite-direction phrase to an otherwise equivalent spatial reasoning problem affects model performance.

### Research Question

**Does adding a negated opposite-direction phrase to an otherwise equivalent spatial reasoning problem change the answer accuracy of language models, and does the effect differ between Turkish and English?**

The experiment preserves the underlying spatial geometry and correct answer while modifying the linguistic representation of one spatial relationship.

## 3. Related Work

Spatial reasoning involves combining directional relations to infer positions not explicitly given in text. StepGame introduced a benchmark for multi-step directional reasoning involving varied expressions and irrelevant or redundant information [1]. This work motivates the use of structured and automatically verifiable spatial problems.

Negation represents a separate linguistic reasoning challenge. Truong et al. identified limitations in language models' handling of negation, including reasoning errors and insensitivity to negative wording [2].

Vrabcová et al. investigated negation using paired multilingual textual entailment datasets and reported that negation performance depended on language and premise characteristics [3]. These findings motivate the Turkish–English comparison in this study.

Our experiment combines multi-step spatial reasoning with a truth-preserving contrastive construction. The objective is to evaluate performance differences between matched question variants rather than to claim that spatial reasoning or negation has not previously been studied.

## 4. Dataset Design

The dataset consists of 56 unique base cases distributed equally across eight direction labels. A separate eight-case pilot dataset was excluded from the final evaluation.

Each base case contains:

- Four distinct points: A, B, C, and D.
- Three one-cell spatial relationships.
- One query asking for the direction of point D relative to point A.
- A deterministic correct answer.
- A predefined incorrect trap direction.

Each base case was converted into four matched prompt variants.

| Condition | Language | Wording | Number of Prompts |
|---|---|---|---:|
| tr_normal | Turkish | Normal | 56 |
| tr_negation | Turkish | Contrastive negation | 56 |
| en_normal | English | Normal | 56 |
| en_negation | English | Contrastive negation | 56 |
| **Total** | | | **224** |

The spatial geometry, relation order, query, and correct answer remain unchanged across all four variants.

### Example: Normal Condition

> Point C is one square east of point B.

### Example: Contrastive Negation Condition

> Point C is not one square west of point B; it is one square east of point B.

The contrastive condition denies the opposite direction while explicitly stating the correct spatial relationship.

### Dataset Distribution

| Property | Value |
|---|---:|
| Full base cases | 56 |
| Pilot base cases | 8 |
| Direction labels | 8 |
| Full cases per direction | 7 |
| Experimental conditions | 4 |
| Full prompts per model | 224 |
| Evaluated models | 2 |
| Final model responses | 448 |
| Random generation seed | 42 |

The full dataset is balanced across all eight direction labels. Therefore, uniform random selection among the eight labels provides a reference accuracy of 12.5%.

## 5. Rule-Based Answer Algorithm

Spatial directions are represented as integer coordinate displacements on a two-dimensional grid. The x-axis increases eastward, and the y-axis increases northward.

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

The deterministic solver assigns an arbitrary origin to a reference point and propagates coordinate displacements through the spatial relationship graph.

The final answer is calculated by subtracting the reference coordinates from the query subject coordinates:

`displacement = position(D) - position(A)`

Only cases with distinct point positions and valid cardinal or diagonal final displacements are accepted.

The answer key is generated entirely through rule-based Python code without querying a language model.

### Trap Direction

For diagnostic purposes, the generator substitutes the opposite direction into the middle spatial relationship and recalculates the final answer.

Cases are restricted to those where this substitution produces a different valid direction.

This alternative answer is stored as the trap direction. Neither the correct answer nor the trap direction is included in the evaluated model's input.

The implementation is available in:

- [answer_calculator.py](answer_calculator.py)
- [dataset_generator.py](dataset_generator.py)
- [Full structured cases](data/full_cases.json)
- [Full prompt dataset](data/dataset.csv)

## 6. Experimental Setup

### 6.1 Evaluated Models

| Model | Hugging Face Identifier |
|---|---|
| Qwen2.5-7B-Instruct | Qwen/Qwen2.5-7B-Instruct |
| Trendyol-LLM-7B-chat-v4.1.0 | Trendyol/Trendyol-LLM-7B-chat-v4.1.0 |

Both models were evaluated through local model inference within a Google Colab GPU environment using Hugging Face Transformers.

No model training or fine-tuning was performed.

### 6.2 Generation Configuration

| Parameter | Configuration |
|---|---|
| Hardware | NVIDIA Tesla T4 |
| Quantization | 4-bit NF4 |
| Computation dtype | float16 |
| Device mapping | Automatic |
| Decoding | Greedy |
| Sampling | Disabled |
| Maximum new tokens | 256 |
| Model mode | Evaluation |
| Experiment date | December 25, 2026 |

Each prompt was evaluated independently using the corresponding model's chat template.

Exact model revisions, dataset checksums, generation parameters, and environment information are recorded in [experiment_config.json](experiment_config.json).

### 6.3 System Prompts

The same language-specific system instructions were used for both models.

**Turkish:**

> Yalnızca istenen yön adını yaz. Açıklama veya ek metin yazma.

**English:**

> Output only the requested direction name. Do not include explanations or additional text.

Only the question prompt and the corresponding system instruction were provided to the model. Expected answers and diagnostic trap labels were excluded from model inputs.

## 7. Pilot Experiments

A separate pilot dataset containing eight base cases and 32 prompt variants was used to evaluate response formatting and establish the final experimental configuration.

Initial pilot experiments examined generation length and output-format compliance. The pilot process resulted in a maximum generation length of 256 tokens and explicit language-specific system instructions shared by both models.

The final controlled pilot produced the following results:

| Model | TR Normal | TR Negation | EN Normal | EN Negation | Total Correct |
|---|---:|---:|---:|---:|---:|
| Qwen | 3/8 | 4/8 | 2/8 | 2/8 | 11/32 |
| Trendyol | 1/8 | 3/8 | 0/8 | 0/8 | 4/32 |

Earlier pilot responses were retained for transparency.

Although the candidate full dataset had already been generated, the final dataset and experimental configuration were frozen after the controlled pilot and before full model evaluation.

The pilot cases were excluded from the final results. Dataset checks confirmed that the pilot and full datasets did not contain identical prompts or overlapping base-case geometries.

Pilot records are available in [results/pilot/](results/pilot/).

## 8. Automatic Scoring

The scoring system requires the model to output exactly one supported direction label in the language of the question.

The normalization procedure applies:

- Unicode NFC normalization.
- Removal of surrounding whitespace.
- Language-aware case normalization, including Turkish dotted and dotless I.
- Removal of one optional final period.

The entire normalized response must match a supported direction label.

Responses are classified into four categories:

| Status | Definition | Score |
|---|---|---:|
| Correct | Valid direction matching the expected answer | 1 |
| Incorrect | Valid direction not matching the expected answer | 0 |
| Invalid | Unsupported label or non-compliant response format | 0 |
| Missing | Empty or absent response | 0 |

Explanatory sentences, unsupported translations, direction codes, and other non-compliant outputs are not accepted.

Accuracy is calculated as:

`Accuracy (%) = 100 × Correct Responses / Total Scheduled Cases`

Invalid and missing responses remain in the denominator.

All decoded model responses are retained without manual correction.

The implementation is available in [scoring.py](scoring.py).

## 9. Results

A total of 448 responses were collected successfully, with 224 responses per model and no recorded execution errors.

### 9.1 Accuracy by Experimental Condition

| Model | Condition | Total | Correct | Incorrect | Invalid | Missing | Accuracy |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen | TR Normal | 56 | 19 | 37 | 0 | 0 | 33.93% |
| Qwen | TR Negation | 56 | 23 | 33 | 0 | 0 | 41.07% |
| Qwen | EN Normal | 56 | 17 | 39 | 0 | 0 | 30.36% |
| Qwen | EN Negation | 56 | 16 | 40 | 0 | 0 | 28.57% |
| Trendyol | TR Normal | 56 | 9 | 42 | 5 | 0 | 16.07% |
| Trendyol | TR Negation | 56 | 14 | 37 | 5 | 0 | 25.00% |
| Trendyol | EN Normal | 56 | 12 | 27 | 17 | 0 | 21.43% |
| Trendyol | EN Negation | 56 | 13 | 14 | 29 | 0 | 23.21% |

![Accuracy Comparison](results/figures/accuracy_comparison.png)

*Figure 1. Accuracy comparison across models and experimental conditions, including the 12.5% uniform random baseline.*

Qwen achieved higher strict accuracy than Trendyol in all four experimental conditions.

The highest observed accuracy was 41.07%, obtained by Qwen under the Turkish negation condition.

### 9.2 Overall Model Performance

| Model | Total | Correct | Incorrect | Invalid | Accuracy |
|---|---:|---:|---:|---:|---:|
| Qwen | 224 | 75 | 149 | 0 | 33.48% |
| Trendyol | 224 | 48 | 120 | 56 | 21.43% |
| **Overall** | **448** | **123** | **269** | **56** | **27.46%** |

Both models achieved overall accuracy above the uniform random baseline. However, their absolute accuracy remained limited under the strict evaluation protocol.

Trendyol produced 56 invalid responses, whereas Qwen produced none. Consequently, differences in strict accuracy reflect both spatial reasoning performance and output-format compliance.

## 10. Paired Transition Analysis

Each normal prompt was paired with its contrastive negation counterpart using the same base-case identifier, model, and language.

Responses with a score of zero, including invalid responses, were treated as incorrect for this analysis.

| Model | Language | Both Correct | Correct → Incorrect | Incorrect → Correct | Both Incorrect | Accuracy Change |
|---|---|---:|---:|---:|---:|---:|
| Qwen | Turkish | 18 | 1 | 5 | 32 | +7.14 pp |
| Qwen | English | 15 | 2 | 1 | 38 | -1.79 pp |
| Trendyol | Turkish | 9 | 0 | 5 | 42 | +8.93 pp |
| Trendyol | English | 10 | 2 | 3 | 41 | +1.79 pp |

![Paired Transitions](results/figures/paired_transitions.png)

*Figure 2. Correct-to-incorrect and incorrect-to-correct transitions between normal and negation conditions.*

Contrastive negation produced a positive net accuracy change in three of the four model-language combinations.

The Turkish conditions showed larger positive changes than the English conditions for both models.

These descriptive results do not support a consistent negative effect of contrastive negation. They also do not establish statistical significance or a general advantage for Turkish spatial reasoning.

## 11. Trap and Error Analysis

### 11.1 Trap-Aligned Errors

A trap-aligned error occurs when a valid incorrect response matches the predefined trap direction.

| Model | Condition | Valid Incorrect | Trap-Aligned | Rate Among All Responses | Rate Among Valid Errors |
|---|---|---:|---:|---:|---:|
| Qwen | TR Normal | 37 | 10 | 17.86% | 27.03% |
| Qwen | TR Negation | 33 | 5 | 8.93% | 15.15% |
| Qwen | EN Normal | 39 | 7 | 12.50% | 17.95% |
| Qwen | EN Negation | 40 | 5 | 8.93% | 12.50% |
| Trendyol | TR Normal | 42 | 10 | 17.86% | 23.81% |
| Trendyol | TR Negation | 37 | 7 | 12.50% | 18.92% |
| Trendyol | EN Normal | 27 | 11 | 19.64% | 40.74% |
| Trendyol | EN Negation | 14 | 6 | 10.71% | 42.86% |

![Trap Analysis](results/figures/trap_analysis.png)

*Figure 3. Percentage of all responses classified as trap-aligned incorrect answers.*

The trap-aligned error rate among all responses decreased under contrastive negation in every model-language combination.

However, the English Trendyol condition showed a slight increase in trap alignment among valid incorrect responses. This conditional rate must be interpreted carefully because the number of invalid responses also increased substantially.

Trap-aligned responses are diagnostic observations and do not establish the internal reasoning mechanism of a model.

### 11.2 Representative Error Examples

The following examples were extracted from the recorded final model responses.

| Case ID | Model | Condition | Expected Answer | Raw Response | Error Type |
|---|---|---|---|---|---|
| full_001 | Qwen | en_normal | northeast | northwest | Incorrect direction |
| full_001 | Qwen | en_negation | northeast | northwest | Incorrect direction |
| full_002 | Qwen | tr_normal | kuzey | kuzeydoğu | Trap-aligned |
| full_002 | Qwen | tr_negation | kuzey | kuzeydoğu | Trap-aligned |
| full_002 | Qwen | en_normal | north | northeast | Trap-aligned |
| full_002 | Qwen | en_negation | north | northeast | Trap-aligned |
| full_002 | Trendyol | en_negation | north | nebze | Invalid label |
| full_003 | Trendyol | en_normal | west | Point D is southwest of point A. | Invalid format |
| full_006 | Trendyol | tr_normal | batı | D noktası, A noktasının güneybatısındadır. | Invalid format |

Three recurring error patterns were identified:

**Incorrect spatial directions:** Models sometimes returned a supported direction label that did not match the deterministic answer.

**Trap-aligned errors:** Some incorrect responses matched the predefined alternative direction. In case `full_002`, Qwen selected the same trap direction across all four conditions. Because this error also occurred in normal prompts, it cannot be attributed exclusively to contrastive negation.

**Output-format violations:** Trendyol frequently generated explanatory sentences or unsupported labels instead of a single direction word. These responses were classified as invalid according to the predetermined scoring rules.

Complete error records are available in [error_analysis.csv](results/full/error_analysis.csv).

## 12. Conclusion

This study evaluated the effect of contrastive negation on spatial reasoning in two large language models using matched Turkish and English prompts.

The results show that contrastive negation did not consistently reduce accuracy. Both models demonstrated improved accuracy in Turkish negation conditions, while the English conditions showed smaller and model-dependent changes.

Qwen achieved higher overall strict accuracy and stronger output-format compliance than Trendyol under the selected experimental configuration.

The findings suggest that the effect of contrastive negation depends on the interaction between model behavior, language, and prompt construction. They do not demonstrate that negation universally improves or reduces spatial reasoning performance.

### Limitations

- The synthetic dataset uses a fixed A–B–C–D spatial chain and a restricted direction vocabulary.
- Contrastive negation increases prompt length and introduces an additional direction word. Its effect cannot be isolated from these accompanying changes.
- Cases were deliberately selected to support a distinct valid trap direction.
- Only two specific models and two languages were evaluated.
- Exact-label scoring measures both reasoning accuracy and output-format compliance.
- Trap-aligned errors do not reveal internal model reasoning mechanisms.
- The potential effect of 4-bit quantization was not independently evaluated.
- Observed accuracy differences are descriptive and should not be generalized beyond the experimental setting.

## 13. Reproducibility

The repository includes the structured datasets, deterministic answer algorithm, automatic scorer, experimental configuration, raw model responses, analysis tables, and figures.

### Repository Structure

```text
negation-trap-spatial-reasoning/
├── data/
│   ├── dataset.csv
│   ├── full_cases.json
│   ├── pilot_cases.json
│   └── pilot_dataset.csv
├── results/
│   ├── pilot/
│   ├── full/
│   └── figures/
├── tests/
├── answer_calculator.py
├── dataset_generator.py
├── scoring.py
├── experiment_config.json
├── PROJECT_PLAN.md
├── negation_trap_model_evaluation.ipynb
├── reproduce_experiment.ipynb
└── README.md
```

### 13.1 Clone the Repository

```bash
git clone https://github.com/kingp4-cmyk/negation-trap-spatial-reasoning.git
cd negation-trap-spatial-reasoning
```

### 13.2 Run Unit Tests

```bash
python -m unittest discover -s tests -v
```

All 29 unit tests passed successfully.

The tests cover deterministic answer calculation, dataset generation, automatic scoring, and pipeline validation.

### 13.3 Reproduce the Analysis

Install the analysis dependencies:

```bash
python -m pip install pandas matplotlib ipython notebook
```

Open `reproduce_experiment.ipynb` from the repository root.

Keep the following configuration:

```python
RERUN_MODELS = False
```

Run the notebook cells in order.

This mode uses the existing raw responses without downloading models or requiring GPU inference. The reproduced analysis tables and figures are saved in `reproduced_results/`.

### 13.4 Rerun Model Inference

For optional model inference, a compatible CUDA-enabled GPU environment and the following additional dependencies are required:

```bash
python -m pip install torch transformers accelerate bitsandbytes sentencepiece
```

Set:

```python
RERUN_MODELS = True
```

The notebook uses the recorded model revisions and generation configuration. A fresh output directory is required because existing raw response files are protected against overwriting.

The original experimental notebook is available in [negation_trap_model_evaluation.ipynb](negation_trap_model_evaluation.ipynb).

### 13.5 Verification

The following verification procedures were completed:

- All 29 unit tests passed.
- Dataset checksums were verified, accounting for platform-specific line endings where necessary.
- All 448 final responses were independently rescored.
- No duplicate model-case-condition records were detected.
- No execution errors were recorded in the final evaluation.
- All six analysis CSV files matched the reproduced results after line-ending normalization.
- All three analysis figures were successfully regenerated.

Analysis reproducibility was verified using the stored model responses. The cleaned reproduction notebook was not independently rerun through the complete GPU inference process.

### 13.6 Experimental Outputs

- [Qwen raw responses](results/full/qwen_full_raw.jsonl)
- [Trendyol raw responses](results/full/trendyol_full_raw.jsonl)
- [Accuracy summary](results/full/accuracy_summary.csv)
- [Combined results](results/full/combined_results.csv)
- [Paired transitions](results/full/paired_transitions.csv)
- [Paired case results](results/full/paired_case_results.csv)
- [Trap analysis](results/full/trap_analysis.csv)
- [Error analysis](results/full/error_analysis.csv)
- [Project plan](PROJECT_PLAN.md)
- [Experimental configuration](experiment_config.json)

## 14. References

[1] Shi, Z., Zhang, Q., & Lipani, A. (2022). *StepGame: A New Benchmark for Robust Multi-Hop Spatial Reasoning in Texts.* AAAI. https://arxiv.org/abs/2204.08292

[2] Truong, T. H., Baldwin, T., Verspoor, K., & Cohn, T. (2023). *Language Models Are Not Naysayers: An Analysis of Language Models on Negation Benchmarks.* https://arxiv.org/abs/2306.08189

[3] Vrabcová, T., Kadlčík, M., Sojka, P., Štefánik, M., & Spiegel, M. (2025). *Negation: A Pink Elephant in the Large Language Models' Room?* https://arxiv.org/abs/2503.22395

## 15. AI Usage Statement

ChatGPT and task-specific AI assistants were used to support literature discovery, project planning, dataset design, implementation of the deterministic solver and scoring system, model integration, experimental pipeline development, debugging, data analysis, visualization, reproducibility checks, and report drafting.

The correct answers were generated using deterministic rule-based Python code rather than language model predictions.

The project members reviewed the implementation, executed the experiments, verified the recorded results, and evaluated the findings. Model responses were retained without manual correction, and AI assistance was not used to alter the experimental outcomes.