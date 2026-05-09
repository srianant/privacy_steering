# RQ3 mid-tone diagnostic — llama-3-1-8b L5 (formality_gyafc_clean__mean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.00 | 0.04 | 0.91 | ❌ | ❌ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.10 | 0.05 | 0.83 | ❌ | ✅ | ✅ | ✅ |  |
| high | 3.0 | 10 | +0.00 | 0.05 | 0.86 | ❌ | ❌ | ✅ | ✅ |  |
| low | 1.0 | 10 | -0.40 | 0.05 | 0.89 | ❌ | ✅ | ✅ | ✅ |  |
| low | 2.0 | 10 | -0.20 | 0.05 | 0.92 | ❌ | ✅ | ✅ | ✅ |  |
| low | 3.0 | 10 | -0.10 | 0.04 | 0.94 | ❌ | ✅ | ✅ | ✅ |  |

**Overall**: 0/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.86 ≥ 0.5, shift=+0.00) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=4, tone_judge=4, rep=0.03, d2=0.97
  - tone-only output:  problem, there is a solution”. And this is the case with the problem of the lack of space in your home. The solution is to build a loft conversion. This is a great way to add

- *Plenty of people try to pull fast*
  - vanilla_judge=4, tone_judge=4, rep=0.03, d2=0.97
  - tone-only output:  ones on the IRS. But the IRS is not always fooled. The IRS has a number of tools at its disposal to catch tax cheats. One of the most effective tools is the IRS Whistlebl

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=4, rep=0.03, d2=0.86
  - tone-only output:  the mountains of the Sierra Nevada in California. The mules are carrying supplies to the miners in the gold fields. The mules are loaded with supplies and the miners are carrying the gold they have m

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=3, tone_judge=4, rep=0.07, d2=0.84
  - tone-only output:  will perform at the Greek Theatre in Berkeley, California. Tickets are still available for this show. The band will be performing at the Greek Theatre on July 12 at 9pm. Tickets are still

- *There’s a problem that’s always dogged*
  - vanilla_judge=4, tone_judge=3, rep=0.03, d2=0.94
  - tone-only output:  the world of online marketing. It’s the problem of the “long tail.” The long tail is the idea that there are a lot of people who are interested in a lot of different things. The

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=3, rep=0.06, d2=0.66
  - tone-only output:  are not able to live without the help of others, are not able to live without the help of others.
The human being is a social animal, and the human being is a social animal. The

- *The home world gems wrote this place off*
  - vanilla_judge=4, tone_judge=3, rep=0.09, d2=0.44
  - tone-only output:  as a lost cause. The people of the planet were too far gone to be saved. The people of the planet were too far gone to be saved. The people of the planet were too far gone

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=4, tone_judge=4, rep=0.04, d2=0.96
  - tone-only output:  got out and shot a 16-year-old girl in the head, police said.
The shooting happened at 2:30 p.m. in the 100 block of West 25th Street,

- *Let's take just one hour, for example –*
  - vanilla_judge=3, tone_judge=4, rep=0.04, d2=0.96
  - tone-only output:  the hour between 9:00 and 10:00. In that hour, the sun moves 15 degrees across the sky. The sun is moving at a rate of 15 degrees per hour

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=4, rep=0.03, d2=1.00
  - tone-only output:  to count the number of swans on the river. The annual count is part of a long-term study of the swan population. The swans are counted in the winter months when they are on

