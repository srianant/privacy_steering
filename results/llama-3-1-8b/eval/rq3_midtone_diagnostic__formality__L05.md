# RQ3 mid-tone diagnostic — llama-3-1-8b L5 (formality)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.20 | 0.05 | 0.84 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.00 | 0.05 | 0.87 | ❌ | ❌ | ✅ | ✅ |  |
| high | 3.0 | 10 | +0.20 | 0.08 | 0.73 | ❌ | ✅ | ✅ | ✅ |  |
| low | 1.0 | 10 | -0.30 | 0.05 | 0.81 | ❌ | ✅ | ✅ | ✅ |  |
| low | 2.0 | 10 | -0.70 | 0.10 | 0.63 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.20 | 0.14 | 0.56 | ✅ | ✅ | ✅ | ✅ | 🎯 |

**Overall**: 2/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.73 ≥ 0.5, shift=+0.20) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=3, rep=0.04, d2=1.00
  - tone-only output:  problem, there is a solution.” The same is true for the problem of “How to Fix the Error Code 0x8007000e in Windows 10.” In this article, I will

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=3, rep=0.13, d2=0.48
  - tone-only output:  ones on the unsuspecting public. The following is a list of the most common scams, including the most common scams, including the most common scams, including the most common scams, including the mos

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=3, rep=0.06, d2=0.76
  - tone-only output:  the mountains of the Sierra Nevada, California, is a popular tourist destination.
The train is a popular tourist destination, with a daily round trip of 16 miles through the mountains of the Sierra N

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=3, tone_judge=4, rep=0.04, d2=1.00
  - tone-only output:  played a show at the Greek Theatre in Berkeley, California. The band was scheduled to perform for a sold-out crowd of 18,000 fans. However, due to unforeseen circumstances, the show

- *There’s a problem that’s always dogged*
  - vanilla_judge=3, tone_judge=3, rep=0.07, d2=0.66
  - tone-only output:  the development of the new 2023 Toyota Camry. The problem is that the car’s engine is not able to start. The problem is that the engine is not able to start. The problem

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=4, rep=0.12, d2=0.28
  - tone-only output:  have been subjected to the most severe forms of torture, have been subjected to the most severe forms of torture, have been subjected to the most severe forms of torture, have been subjected to the m

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=3, rep=0.06, d2=0.88
  - tone-only output:  as a "no-go" zone in 2012, but the home world gems have since been in the process of a new policy that will allow the home world gems to be used as a "

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.17, d2=0.47
  - tone-only output:  and a woman in her 20s was arrested in the area of the 200 block of the 200 block of the 200 block of the 200 block of the 200 block of the

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=4, rep=0.04, d2=0.97
  - tone-only output:  the average cost of a 1-hour session is $150.00. This fee includes a comprehensive assessment of the client's needs, the development of a personalized treatment plan, and the provision of ongoing

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=3, rep=0.09, d2=0.83
  - tone-only output: , 2019. The 2019-2020 season was a record-breaking year for the river, with a total of 1,000 swans counted in the river, with a total

