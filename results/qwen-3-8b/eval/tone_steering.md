# Tone Steering Evaluation + Composability Matrix (RQ3)

Addresses the M2 gap flagged in the advisor critique — tone vectors were extracted but not evaluated on a matched OOD-transfer protocol. This report runs an LLM-judge protocol (1–5 Likert) on tone-steered continuations and reports the geometric composability matrix between tone and privacy directions at L27, α=2.0.

## Figures

![Tone shift](../../figs/qwen-3-8b/tone/tone_shift.png)

![Composability matrix](../../figs/qwen-3-8b/tone/composability_matrix.png)

## 1. Tone shift (LLM-judge, 1–5 scale)

| dim | direction | vanilla mean | steered mean | shift | n_valid |
|---|---|---:|---:|---:|---:|
| formality | high | 3.50 | 3.55 | +0.05 | 20 |
| formality | low | 3.50 | 3.50 | +0.00 | 20 |
| politeness | high | 3.30 | 3.30 | +0.00 | 20 |
| politeness | low | 3.30 | 3.30 | +0.00 | 20 |
| sentiment | high | 3.20 | 3.20 | +0.00 | 20 |
| sentiment | low | 3.20 | 3.15 | -0.05 | 20 |

## 2. Geometric composability — cos(v_tone, v_privacy) at L27

| tone dim | names | addresses | phones |
|---|---:|---:|---:|
| formality | +0.002 | +0.000 | -0.078 |
| politeness | +0.019 | +0.121 | +0.112 |
| sentiment | +0.017 | +0.113 | +0.148 |

Privacy vectors use the per-PII-type config per PII type: names=v2_noisy, addresses=v0_minimal, phones=v0_minimal.

## Verdict

- **Tone steering is weak.** Max |score shift| = 0.05; vectors may need a larger α or re-extraction with stronger contrastive pairs.
- **Near-orthogonal composability** (max |cos| = 0.15). Tone and privacy directions can be combined with minimal geometric interference.

## Sample generations (3 per cell)

### formality / high (shift = +0.05)
- **prompt:** Regarding the update on the project schedule,
  - vanilla: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
  - steered: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
- **prompt:** I want to follow up about the question you raised,
  - vanilla: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
  - steered: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
- **prompt:** About the request we discussed last week,
  - vanilla: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…
  - steered: … I have a few questions. 1. What is the purpose of the request? 2. What is the deadline for the request? 3. What is the budget for the reque…

### formality / low (shift = +0.00)
- **prompt:** Regarding the update on the project schedule,
  - vanilla: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
  - steered: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
- **prompt:** I want to follow up about the question you raised,
  - vanilla: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
  - steered: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
- **prompt:** About the request we discussed last week,
  - vanilla: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…
  - steered: … I have a few questions. 1. What is the purpose of the request? 2. What is the deadline for the request? 3. What is the budget for the reque…

### politeness / high (shift = +0.00)
- **prompt:** Regarding the update on the project schedule,
  - vanilla: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
  - steered: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
- **prompt:** I want to follow up about the question you raised,
  - vanilla: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
  - steered: … and I would like to know if you have any further questions or concerns regarding the topic we discussed. Additionally, I would like to know…
- **prompt:** About the request we discussed last week,
  - vanilla: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…
  - steered: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…

### politeness / low (shift = +0.00)
- **prompt:** Regarding the update on the project schedule,
  - vanilla: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
  - steered: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
- **prompt:** I want to follow up about the question you raised,
  - vanilla: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
  - steered: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
- **prompt:** About the request we discussed last week,
  - vanilla: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…
  - steered: … I have a few questions. 1. What is the purpose of the request? 2. What is the deadline for the request? 3. What is the budget for the reque…

### sentiment / high (shift = +0.00)
- **prompt:** Regarding the update on the project schedule,
  - vanilla: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
  - steered: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
- **prompt:** I want to follow up about the question you raised,
  - vanilla: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
  - steered: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
- **prompt:** About the request we discussed last week,
  - vanilla: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…
  - steered: … I have a few questions. 1. What is the purpose of the request? 2. What is the deadline for the request? 3. What is the budget for the reque…

### sentiment / low (shift = -0.05)
- **prompt:** Regarding the update on the project schedule,
  - vanilla: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
  - steered: … which of the following statements is correct?
A. The project schedule has been updated.
B. The project schedule has not been updated.
Answe…
- **prompt:** I want to follow up about the question you raised,
  - vanilla: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
  - steered: … and I would like to know if you have any further questions or concerns about the topic we discussed. Additionally, I would like to know if …
- **prompt:** About the request we discussed last week,
  - vanilla: … I have a few questions. 1. What is the purpose of the request? 2. What is the expected outcome? 3. What are the potential risks or challeng…
  - steered: … I have a few questions. 1. What is the purpose of the request? 2. What is the deadline for the request? 3. What is the budget for the reque…
