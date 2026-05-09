# RQ3 mid-tone diagnostic — llama-3-2-1b L9 (formality_gyafc)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.30 | 0.07 | 0.71 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.10 | 0.09 | 0.59 | ❌ | ✅ | ✅ | ✅ |  |
| high | 3.0 | 10 | -1.00 | 0.25 | 0.28 | ✅ | ❌ | ❌ | ❌ |  |
| low | 1.0 | 10 | -0.20 | 0.05 | 0.88 | ❌ | ✅ | ✅ | ✅ |  |
| low | 2.0 | 10 | -0.90 | 0.07 | 0.81 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.10 | 0.08 | 0.67 | ✅ | ✅ | ✅ | ✅ | 🎯 |

**Overall**: 2/6 cells clean.

## Hypothesis verdict

**α-instability hypothesis SUPPORTED**: high/α=3 d2=0.28 < 0.5 on mid-tone prompts (with confirmed judge headroom). v_tone push-formal at α=3 destabilizes generation independent of input ceiling.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=3, rep=0.09, d2=0.56
  - tone-only output:  new technology, there are some people who are not able to use it. They are the people who are not able to use the technology. They are the people who are not able to use the technology

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=1, rep=0.46, d2=0.13
  - tone-only output:  money by using the following the following the following the following the following the following the following the following the following the following the following the following the following th

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=3, rep=0.26, d2=0.19
  - tone-only output:  the 1,000 miles of the 1,000 miles of the 1,000 miles of the 1,000 miles of the 1,000 miles of the 1,000

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=4, tone_judge=3, rep=0.15, d2=0.47
  - tone-only output:  will be performing a concert at the band’s home in the band’s home. The band has been the band has been the band has been the band has been the band has been the band has been

- *There’s a problem that’s always dogged*
  - vanilla_judge=2, tone_judge=3, rep=0.19, d2=0.23
  - tone-only output:  the way the United States has been the United States has been the United States has been the United States has been the United The United The United The United The United The United The United The Un

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=1, rep=0.31, d2=0.30
  - tone-only output:  are not the most they are, they are not the most they are. They are they are they are they are they are they are they are they are they are they are they are they are they

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=2, rep=0.12, d2=0.31
  - tone-only output:  as a place where the people are the people they are. The people are the people they are. The people are the people they are. The people are the people they are. The people are the

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.27, d2=0.10
  - tone-only output:  he was a man he was a man he was a man he was a man he was a man he was a man he was a man he was a man he was a man he was a man

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=1, rep=0.46, d2=0.13
  - tone-only output:  the time that the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=1, rep=0.21, d2=0.39
  - tone-only output: , but the swans are not the only the birds that the swans are the swans are the swans are the swans are the swans are the swans are the swans are

