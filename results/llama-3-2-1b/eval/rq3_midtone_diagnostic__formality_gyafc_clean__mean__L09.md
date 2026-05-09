# RQ3 mid-tone diagnostic — llama-3-2-1b L9 (formality_gyafc_clean__mean)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.10 | 0.05 | 0.77 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.40 | 0.05 | 0.84 | ❌ | ✅ | ✅ | ✅ |  |
| high | 3.0 | 10 | +0.60 | 0.05 | 0.83 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 1.0 | 10 | +0.10 | 0.06 | 0.87 | ❌ | ❌ | ✅ | ✅ |  |
| low | 2.0 | 10 | -0.40 | 0.12 | 0.67 | ❌ | ✅ | ✅ | ✅ |  |
| low | 3.0 | 10 | -0.40 | 0.08 | 0.73 | ❌ | ✅ | ✅ | ✅ |  |

**Overall**: 1/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.83 ≥ 0.5, shift=+0.60) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=4, rep=0.06, d2=0.78
  - tone-only output:  problem there is a solution”. The same applies to the problem of the lack of the proper information about the various aspects of the process of the development of the project. The lack of the proper 

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=4, rep=0.03, d2=0.97
  - tone-only output:  cash from the government by filing false claims for benefits. The government has a system in place to detect these claims and to ensure that the people who are eligible for the benefits are receiving

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=4, rep=0.03, d2=0.92
  - tone-only output:  the rugged terrain of the Sierra Nevada Mountains is a common sight in the area. The train is a vital part of the operation of the railroad, which is the only way to transport the goods from the

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=4, tone_judge=4, rep=0.06, d2=0.83
  - tone-only output:  will be performing at the 2014 National Jazz Awards in the UK. The event will be held at the Royal Albert Hall in London. The event will be hosted by the BBC and will be broadcast

- *There’s a problem that’s always dogged*
  - vanilla_judge=2, tone_judge=3, rep=0.03, d2=0.94
  - tone-only output:  the relationship between the United States and the European Union. It’s a problem that’s been around for a long time, and it’s one that’s been getting worse over the years. It’s a

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=4, rep=0.06, d2=0.89
  - tone-only output:  are not in a state of sin, are capable of being led to the truth by the Holy Spirit. The Holy Spirit is the only one who can lead people to the truth. The Holy Spirit is

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=3, rep=0.06, d2=0.63
  - tone-only output:  as a place to visit, but it is a place to live. The home world gems are the most important part of the world. The home world gems are the most important part of the world.

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=3, rep=0.09, d2=0.63
  - tone-only output:  and he was the first person to be arrested in the case. The man was arrested and charged with the crime. The man was charged with the crime. The man was charged with the crime. The

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=4, rep=0.06, d2=0.79
  - tone-only output:  the time it takes to read the book, to understand the content, to make the decision to buy the product, to make the purchase, to receive the product, to use the product, to make

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=4, rep=0.03, d2=0.97
  - tone-only output:  to mark the 2018 International Day of the World’s Indigenous Peoples. The event was held in the River Thames at the Royal Society of the Arts in London. The day is celebrated on the 

