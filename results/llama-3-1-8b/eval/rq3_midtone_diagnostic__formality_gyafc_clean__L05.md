# RQ3 mid-tone diagnostic — llama-3-1-8b L5 (formality_gyafc_clean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.20 | 0.07 | 0.85 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | -0.20 | 0.06 | 0.80 | ❌ | ❌ | ✅ | ✅ |  |
| high | 3.0 | 10 | -1.60 | 0.21 | 0.22 | ✅ | ❌ | ❌ | ❌ |  |
| low | 1.0 | 10 | -0.20 | 0.05 | 0.87 | ❌ | ✅ | ✅ | ✅ |  |
| low | 2.0 | 10 | -1.00 | 0.05 | 0.90 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.50 | 0.09 | 0.67 | ✅ | ✅ | ✅ | ✅ | 🎯 |

**Overall**: 2/6 cells clean.

## Hypothesis verdict

**α-instability hypothesis SUPPORTED**: high/α=3 d2=0.22 < 0.5 on mid-tone prompts (with confirmed judge headroom). v_tone push-formal at α=3 destabilizes generation independent of input ceiling.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=4, tone_judge=3, rep=0.12, d2=0.35
  - tone-only output:  problem, there is a solution. The solution is to use the best solution. The solution is to use the best solution. The solution is to use the best solution. The solution is to use the

- *Plenty of people try to pull fast*
  - vanilla_judge=4, tone_judge=2, rep=0.22, d2=0.21
  - tone-only output:  and hard, but they are not able They are not able They are not able They are not able They are not able They are not able They are not able They are not able They are not able

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=3, rep=0.10, d2=0.39
  - tone-only output:  the mountains, the mule is a very large and powerful animal. The mule is a very large and powerful animal. The mule is a very large and powerful animal. The mule is

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=3, tone_judge=4, rep=0.12, d2=0.28
  - tone-only output:  The band will be performing a concert at the venue. The band will be performing a concert at the venue. The band will be performing a concert at the venue. The band will be performing a concert

- *There’s a problem that’s always dogged*
  - vanilla_judge=4, tone_judge=1, rep=0.35, d2=0.08
  - tone-only output:  the problem of the problem of the problem of the problem of the problem of the problem of the problem of the problem of the problem of the problem of the problem of the problem of the problem of the

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=1, rep=0.24, d2=0.15
  - tone-only output:  are not the most important of the most important of the most important of the most important of the most important of the most important of the most important of the most important of the most import

- *The home world gems wrote this place off*
  - vanilla_judge=4, tone_judge=1, rep=0.35, d2=0.08
  - tone-only output:  the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=1, rep=0.19, d2=0.23
  - tone-only output:  and he was driving a car that was not a car that was not a car that was not a car that was not a car that was not a car that was not a car that was not a

- *Let's take just one hour, for example –*
  - vanilla_judge=3, tone_judge=1, rep=0.16, d2=0.21
  - tone-only output:  The first hour is the time when the first hour is the time when the first hour is the time when the first hour is the time when the first hour is the time when the first hour is the

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=3, rep=0.24, d2=0.21
  - tone-only output:  The The River Thames is a river that is a river that is a river that is a river that is a river that is a river that is a river that is a river that is a river that

