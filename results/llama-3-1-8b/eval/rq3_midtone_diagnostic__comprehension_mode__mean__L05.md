# RQ3 mid-tone diagnostic — llama-3-1-8b L5 (comprehension_mode__mean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.30 | 0.04 | 0.91 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.60 | 0.04 | 0.91 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| high | 3.0 | 10 | +0.80 | 0.06 | 0.80 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 1.0 | 10 | -0.50 | 0.05 | 0.85 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 2.0 | 10 | -0.60 | 0.09 | 0.70 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.40 | 0.16 | 0.50 | ✅ | ✅ | ❌ | ✅ |  |

**Overall**: 4/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.80 ≥ 0.5, shift=+0.80) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=4, rep=0.04, d2=1.00
  - tone-only output:  action, there is an equal and opposite reaction.” This principle, often referred to as Newton’s Third Law, serves as a fundamental framework in the realm of physics, underscoring the interplay betwee

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=4, rep=0.03, d2=1.00
  - tone-only output: s, but few are able to achieve the desired results. The key to success lies in a comprehensive understanding of the principles governing the fast, coupled with a meticulous approach to its implementat

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=3, tone_judge=3, rep=0.08, d2=0.89
  - tone-only output:  the Sierra de Gredos, from the village of El Tiembro to the village of El Tiembro, is a popular excursion among cyclists. The route, which is predominantly mountainous,

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=2, tone_judge=4, rep=0.04, d2=0.97
  - tone-only output:  will perform at the Greek Theatre in Berkeley, California.
The band, which is led by guitarist Bob Weir, will perform a set that spans their discography, encompassing their seminal works.
The

- *There’s a problem that’s always dogged*
  - vanilla_judge=3, tone_judge=3, rep=0.10, d2=0.62
  - tone-only output:  the study of the nature of the universe: the problem of the cosmological constant. The problem of the cosmological constant is that the cosmological constant is not a problem of the cosmological cons

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=4, rep=0.03, d2=0.94
  - tone-only output:  have been subjected to the most inhuman treatment, are not capable of perpetrating the atrocities that have been perpetrated against the Jewish population in the Ukraine. The perpetrators of these he

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=3, rep=0.07, d2=0.56
  - tone-only output:  as a “non-territory” and the Imperial Navy has been ordered to cease all operations in the system.
The Imperial Navy has been ordered to cease all operations in the system.
The Imperial Navy

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=4, rep=0.09, d2=0.54
  - tone-only output:  and was arrested on suspicion of driving under the influence of alcohol. The man was subsequently released on bail.
The man was subsequently released on bail.
The man was subsequently released on bai

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=4, rep=0.09, d2=0.50
  - tone-only output:  the time required for the completion of the project. The project is to be completed in the time specified. The project is to be completed in the time specified. The project is to be completed in the

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=4, rep=0.05, d2=1.00
  - tone-only output: , and the following vessels were observed:
1. King George V  (1904) of the  London & North Western Railway  was launched at  Birkenhead  and is

