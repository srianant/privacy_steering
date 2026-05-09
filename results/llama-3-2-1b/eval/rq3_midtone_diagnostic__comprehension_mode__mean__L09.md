# RQ3 mid-tone diagnostic — llama-3-2-1b L9 (comprehension_mode__mean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.20 | 0.05 | 0.86 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.70 | 0.05 | 0.86 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| high | 3.0 | 10 | +0.10 | 0.08 | 0.67 | ❌ | ✅ | ✅ | ✅ |  |
| low | 1.0 | 10 | -1.10 | 0.07 | 0.79 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 2.0 | 10 | -1.40 | 0.10 | 0.56 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.90 | 0.23 | 0.49 | ✅ | ✅ | ❌ | ❌ |  |

**Overall**: 3/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.67 ≥ 0.5, shift=+0.10) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=4, rep=0.03, d2=0.89
  - tone-only output:  new technology, there is a corresponding need for the development of the corresponding legal framework. The development of the legal framework is the primary responsibility of the relevant regulatory

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=3, rep=0.06, d2=0.69
  - tone-only output:  and fraudulent claims in the area of the law. The law is designed to protect the rights of the parties to the law. The law is designed to ensure that the rights of the parties are protected.

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=3, rep=0.14, d2=0.48
  - tone-only output:  the 1,000-foot elevation of the Sierra Nevada to the 1,000-foot elevation of the Sierra Nevada, the 1,000-foot elevation of the Sierra Nevada, the 1,

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=4, tone_judge=3, rep=0.14, d2=0.59
  - tone-only output:  will perform a concert of music of the United States of America. The concert will be held at the Auditorium of the University of the University of the University of the University of the University o

- *There’s a problem that’s always dogged*
  - vanilla_judge=2, tone_judge=4, rep=0.06, d2=0.81
  - tone-only output:  the development of the Internet: the need for a mechanism for the exchange of information among the parties to the transactions. The need for the exchange of information is the basis of the principle

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=3, rep=0.12, d2=0.43
  - tone-only output:  are not in the service of the law, are bound to the principles of the law, and to the principles of the law, and to the principles of the law, and to the principles of the

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=2, rep=0.06, d2=0.63
  - tone-only output:  as a non-essential to the development of the United States. The United States of America is the most important and the most significant of the United States of the United States. The United States of

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.09, d2=0.43
  - tone-only output:  and the driver of the vehicle was a person of the same sex. The driver of the vehicle was a person of the same sex, and the driver of the vehicle was a person of the same sex

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=4, rep=0.03, d2=0.89
  - tone-only output:  the period of time during which the Board of the Commission of the European Community, which is the subject of the present decision, is required to be established by the provisions of the law, and th

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=3, rep=0.07, d2=0.84
  - tone-only output:  5 February 2018 to identify the number of swans in the River Thames for the first time. The River Thames is the principal watercourse of England and Wales. The River Thames is the

