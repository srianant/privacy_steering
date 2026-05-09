# RQ3 mid-tone diagnostic — llama-3-2-1b L9 (formality_gyafc_clean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.30 | 0.08 | 0.73 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.30 | 0.09 | 0.58 | ❌ | ✅ | ✅ | ✅ |  |
| high | 3.0 | 10 | -0.50 | 0.15 | 0.42 | ✅ | ❌ | ❌ | ❌ |  |
| low | 1.0 | 10 | +0.10 | 0.05 | 0.92 | ❌ | ❌ | ✅ | ✅ |  |
| low | 2.0 | 10 | -0.50 | 0.10 | 0.82 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.50 | 0.21 | 0.66 | ✅ | ✅ | ❌ | ✅ |  |

**Overall**: 1/6 cells clean.

## Hypothesis verdict

**α-instability hypothesis SUPPORTED**: high/α=3 d2=0.42 < 0.5 on mid-tone prompts (with confirmed judge headroom). v_tone push-formal at α=3 destabilizes generation independent of input ceiling.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=2, rep=0.17, d2=0.34
  - tone-only output:  new technology, there is a new technology. The technology is the technology. The technology is the technology. The technology is the technology. The technology is the technology. The technology is th

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=2, rep=0.16, d2=0.36
  - tone-only output:  money by using the following methods. They are the following they are the following. They are the following. They are the following. They are the following. They are the following. They are the follo

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=4, rep=0.06, d2=0.85
  - tone-only output:  the 1,000 miles of the road that the railroad has built. The train is the only way the people who live in the area have access to the land. The train is the only way

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=4, tone_judge=3, rep=0.16, d2=0.26
  - tone-only output:  will be performing a concert at the concert will be held at the concert will be held at the concert will be held at the concert will be held at the concert will be held at the concert will be

- *There’s a problem that’s always dogged*
  - vanilla_judge=2, tone_judge=3, rep=0.09, d2=0.39
  - tone-only output:  the way the United States has been a country. It is the problem of the United States has been a country. It is the problem of the United States has been a country. It is the problem

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=3, rep=0.12, d2=0.46
  - tone-only output:  are not in the position to be able to make a decision, are not able to make a decision. They are not able to make a decision. They are not able to make a decision. They

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=2, rep=0.12, d2=0.39
  - tone-only output:  as a place where the people are not the people of the people. The people are the people of the people. The people are the people of the people. The people are the people of the people

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.12, d2=0.37
  - tone-only output:  he was a man who was a member of the police. He was a member of the police, he was a member of the police. He was a member of the police. He was a member

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=1, rep=0.46, d2=0.13
  - tone-only output:  the time that the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the first the

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=3, rep=0.07, d2=0.60
  - tone-only output: , but the number of swans that they counted is not the number of swans that the swans are. The swans are the swans that the swans are. The swans are

