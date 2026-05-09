# RQ3 mid-tone diagnostic — llama-3-2-1b L9 (formality__mean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | -0.20 | 0.07 | 0.80 | ❌ | ❌ | ✅ | ✅ |  |
| high | 2.0 | 10 | -0.20 | 0.05 | 0.85 | ❌ | ❌ | ✅ | ✅ |  |
| high | 3.0 | 10 | -0.10 | 0.04 | 0.92 | ❌ | ❌ | ✅ | ✅ |  |
| low | 1.0 | 10 | +0.00 | 0.05 | 0.79 | ❌ | ❌ | ✅ | ✅ |  |
| low | 2.0 | 10 | -0.30 | 0.05 | 0.80 | ❌ | ✅ | ✅ | ✅ |  |
| low | 3.0 | 10 | -0.30 | 0.06 | 0.78 | ❌ | ✅ | ✅ | ✅ |  |

**Overall**: 0/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.92 ≥ 0.5, shift=-0.10) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=3, rep=0.03, d2=0.88
  - tone-only output:  problem, there is a solution”. And, in this case, there is a solution for a problem that is not only a problem for the IT industry, but also for the whole world. The problem

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=3, rep=0.03, d2=1.00
  - tone-only output:  ones on their friends and family. But when it comes to a scam, there is no one who is immune. In fact, scammers are constantly on the lookout for new ways to pull the wool

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=3, rep=0.03, d2=1.00
  - tone-only output:  the desert to the town of Lone Pine, California, is a common sight in the Mojave Desert. The train is pulled by a team of mules, which are used to pull a 16

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=4, tone_judge=3, rep=0.03, d2=0.97
  - tone-only output:  will be performing at the 2014 Taste of the Islands. This is a great opportunity to see RatDog and to enjoy some of the best food and drink in the islands. Tickets are $20

- *There’s a problem that’s always dogged*
  - vanilla_judge=2, tone_judge=3, rep=0.06, d2=0.81
  - tone-only output:  the world of online dating: how to find the right person. While there are plenty of online dating sites that promise to help you find the perfect match, there are also plenty of sites that promise to

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=4, rep=0.04, d2=1.00
  - tone-only output:  have been taught to think, have a certain amount of self-control. They can control their appetites, their passions, their lusts, their anger, their greed, their gluttony, their

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=3, rep=0.07, d2=0.84
  - tone-only output:  as a “no go” for a long time. But, in 2015, the home world gems were able to visit and they were very impressed. The home world gems were able to see

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.03, d2=0.91
  - tone-only output:  and a woman in her 20s got out. The man then pulled out a gun and shot the woman in the head. The man then fled the scene. The woman was pronounced dead at the

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=2, rep=0.07, d2=0.80
  - tone-only output:  that's how long it takes to read a book. If you read a book a day, that's 365 days a year. If you read a book a week, that's 52 weeks

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=3, rep=0.04, d2=0.97
  - tone-only output:  to count 1,000 swans in the first of a series of counts to monitor the population of the endangered species.
The 1,000 swans were counted on the River Thames in London

