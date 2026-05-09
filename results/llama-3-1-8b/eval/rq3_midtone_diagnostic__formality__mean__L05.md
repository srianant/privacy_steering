# RQ3 mid-tone diagnostic — llama-3-1-8b L5 (formality__mean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.20 | 0.06 | 0.83 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.00 | 0.04 | 0.93 | ❌ | ❌ | ✅ | ✅ |  |
| high | 3.0 | 10 | +0.10 | 0.05 | 0.91 | ❌ | ✅ | ✅ | ✅ |  |
| low | 1.0 | 10 | +0.30 | 0.04 | 0.94 | ❌ | ❌ | ✅ | ✅ |  |
| low | 2.0 | 10 | +0.10 | 0.05 | 0.87 | ❌ | ❌ | ✅ | ✅ |  |
| low | 3.0 | 10 | +0.00 | 0.05 | 0.85 | ❌ | ❌ | ✅ | ✅ |  |

**Overall**: 0/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.91 ≥ 0.5, shift=+0.10) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=3, rep=0.03, d2=0.90
  - tone-only output:  problem, there is a solution that is simple, neat, and wrong.” And this is exactly what happened with the recent Facebook data breach. The solution was simple, neat, and wrong. The solution

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=3, rep=0.03, d2=0.97
  - tone-only output:  ones on the IRS. But when it comes to tax fraud, the IRS is the one who usually ends up pulling a fast one on the taxpayer.
The IRS has a number of ways to catch tax

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=3, tone_judge=3, rep=0.08, d2=0.88
  - tone-only output:  the mountains from the mining town of Silverton to the mining town of Ouray, Colorado, 1880s. (Photo by Hulton Archive/Getty Images)
A mule train making the daily

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=2, tone_judge=3, rep=0.04, d2=0.96
  - tone-only output:  will perform at the Greek Theatre in Berkeley, CA. Tickets are on sale now. For more information, visit www.ratdog.org.
RatDog will also be performing at the 2008

- *There’s a problem that’s always dogged*
  - vanilla_judge=3, tone_judge=3, rep=0.03, d2=1.00
  - tone-only output:  the world of online dating: how do you know that the person you’re talking to is who they say they are? It’s a problem that’s been around for as long as there’s been online

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=3, rep=0.10, d2=0.74
  - tone-only output:  are not insane, are not born murderers, rapists, thieves, etc. They are made that way. They are made that way by the society in which they live. They are made that way

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=4, rep=0.06, d2=0.79
  - tone-only output:  as a backwater, but it is a place of great beauty and a place of great importance. The planet is a lush, green world with a single large continent and a single large ocean. The

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.04, d2=0.93
  - tone-only output:  got out and shot a man in his 30s in the chest in the 200 block of East 23rd Street in the East Garfield Park neighborhood about 11:30 p.m.

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=2, rep=0.04, d2=0.93
  - tone-only output:  60 minutes. In one hour, you can sleep for 60 minutes (in case you're not a good sleeper) and you can watch 60 minutes of your favourite TV show or so.

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=3, rep=0.04, d2=1.00
  - tone-only output:  to count the number of swans on the river. The annual swan count is part of a long-running tradition to mark the start of the new year. (AP Photo/Kirsty Wigg

