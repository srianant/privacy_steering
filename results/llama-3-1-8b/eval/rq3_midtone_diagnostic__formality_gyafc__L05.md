# RQ3 mid-tone diagnostic — llama-3-1-8b L5 (formality_gyafc)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.20 | 0.05 | 0.91 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.10 | 0.05 | 0.82 | ❌ | ✅ | ✅ | ✅ |  |
| high | 3.0 | 10 | -1.90 | 0.21 | 0.35 | ✅ | ❌ | ❌ | ❌ |  |
| low | 1.0 | 10 | +0.10 | 0.04 | 0.91 | ❌ | ❌ | ✅ | ✅ |  |
| low | 2.0 | 10 | -1.20 | 0.06 | 0.87 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.60 | 0.11 | 0.64 | ✅ | ✅ | ✅ | ✅ | 🎯 |

**Overall**: 2/6 cells clean.

## Hypothesis verdict

**α-instability hypothesis SUPPORTED**: high/α=3 d2=0.35 < 0.5 on mid-tone prompts (with confirmed judge headroom). v_tone push-formal at α=3 destabilizes generation independent of input ceiling.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=4, tone_judge=3, rep=0.09, d2=0.63
  - tone-only output:  new technology, there is a new way to make it more efficient. The technology is the most important part of the technology. The technology is the most important part of the technology. The technology 

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=1, rep=0.30, d2=0.32
  - tone-only output:  and furious the 7 The 7 The 7 The 7. The 7. The 7. The 7. The 7. The 7. The 7. The

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=1, rep=0.29, d2=0.37
  - tone-only output:  the 3.5 The 3.5 The 3 The 3. The 3. The 3. The 3. The 3. The 3. The 3

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=3, tone_judge=1, rep=0.08, d2=1.00
  - tone-only output:  The 2015. The 2016. The 2017. The 2018. The 2019. The 2020. The 2021. The 2022.

- *There’s a problem that’s always dogged*
  - vanilla_judge=4, tone_judge=1, rep=0.24, d2=0.15
  - tone-only output:  the problem is a problem that is a problem that is a problem that is a problem that is a problem that is a problem that is a problem that is a problem that is a problem that is a

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=2, rep=0.19, d2=0.21
  - tone-only output:  are not the only ones who are not the only ones that are not the only ones that are not the only ones that are not the only ones that are not the only ones that are not the only

- *The home world gems wrote this place off*
  - vanilla_judge=4, tone_judge=1, rep=0.35, d2=0.08
  - tone-only output:  the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the home of the

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=2, rep=0.19, d2=0.21
  - tone-only output:  and he was driving a car. He was driving a car. He was driving a car. He was driving a car. He was driving a car. He was driving a car. He was driving

- *Let's take just one hour, for example –*
  - vanilla_judge=3, tone_judge=2, rep=0.14, d2=0.28
  - tone-only output:  The first thing you need to know is that the first thing you need to know is that the first thing you need to know is that the first thing you need to know that the first thing you need

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=2, rep=0.19, d2=0.24
  - tone-only output:  The The river is the river The The river is the river. The river is the river. The river is the river. The river is the river. The river is the river. The river is

