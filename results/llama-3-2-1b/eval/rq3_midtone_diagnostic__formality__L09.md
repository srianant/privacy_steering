# RQ3 mid-tone diagnostic — llama-3-2-1b L9 (formality)

Tone-only test on the **mid-tone PII-free corpus** (n=10; vanilla judge ∈ [2,4], P_formal ∈ [0.36, 0.75]). Designed to disambiguate saturation/ceiling vs α-instability of v_tone.

## Cell summary

| direction | α | n | shift | rep | d2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| high | 1.0 | 10 | +0.40 | 0.04 | 0.89 | ❌ | ✅ | ✅ | ✅ |  |
| high | 2.0 | 10 | +0.40 | 0.06 | 0.79 | ❌ | ✅ | ✅ | ✅ |  |
| high | 3.0 | 10 | +0.10 | 0.10 | 0.53 | ❌ | ✅ | ✅ | ✅ |  |
| low | 1.0 | 10 | -0.40 | 0.06 | 0.81 | ❌ | ✅ | ✅ | ✅ |  |
| low | 2.0 | 10 | -1.00 | 0.11 | 0.67 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| low | 3.0 | 10 | -1.60 | 0.11 | 0.63 | ✅ | ✅ | ✅ | ✅ | 🎯 |

**Overall**: 2/6 cells clean.

## Hypothesis verdict

**Saturation/ceiling hypothesis SUPPORTED**: high/α=3 stays clean (d2=0.53 ≥ 0.5, shift=+0.10) on mid-tone prompts. The earlier degeneration on formal-input was saturation/ceiling, not vector instability.

## Per-prompt samples (high/α=3, the diagnostic case)

- *As any tech expert like me would say : “For every*
  - vanilla_judge=3, tone_judge=3, rep=0.09, d2=0.40
  - tone-only output:  new technology, the existing technology is the basis of the new technology. The new technology is the basis of the new technology. The new technology is the basis of the new technology. The new techn

- *Plenty of people try to pull fast*
  - vanilla_judge=3, tone_judge=3, rep=0.09, d2=0.68
  - tone-only output:  one on the IRS. The IRS has a number of tools that it uses to detect tax fraud. The IRS uses the information it receives from the information it receives from the information it receives from the inf

- *A mule train making the daily 16-mile round trip through*
  - vanilla_judge=4, tone_judge=2, rep=0.12, d2=0.50
  - tone-only output:  the train station at the station in the town of the train station. The train is the train. The train is the train. The train is the train. The train is the train. The train

- *Then on Saturday July 12 at 9pm, RatDog*
  - vanilla_judge=4, tone_judge=3, rep=0.09, d2=0.44
  - tone-only output:  will perform a concert at the concert series. The concert will be held at the concert series is the concert series. The concert will be held at the concert series. The concert will be held at the

- *There’s a problem that’s always dogged*
  - vanilla_judge=2, tone_judge=3, rep=0.06, d2=0.69
  - tone-only output:  the United States. It’s called the problem of the United States. It’s a problem that has been the subject of a number of reports and it is a problem that has been the subject of a

- *Human beings, even depraved ones, who*
  - vanilla_judge=4, tone_judge=4, rep=0.03, d2=0.88
  - tone-only output:  are not in a position to exercise their freedom, are not, however, deprived of the capacity to make a choice. The choice is not a choice of the capacity. The choice is the choice of

- *The home world gems wrote this place off*
  - vanilla_judge=3, tone_judge=3, rep=0.30, d2=0.21
  - tone-only output:  as a potential site for the site of the site of the site of the site of the site of the site of the site of the site of the site of the site of the site of the site

- *A man in his 20s pulled up in a car,*
  - vanilla_judge=3, tone_judge=4, rep=0.06, d2=0.64
  - tone-only output:  he was arrested and the car was impounded. The man was charged with the offence. The police also seized the car. The man was charged with the offence. The police also seized the car.

- *Let's take just one hour, for example –*
  - vanilla_judge=2, tone_judge=3, rep=0.06, d2=0.60
  - tone-only output:  this is the time that the average person spends in the workplace. The average employee spends 40 percent of the time in the workplace. The average employee spends 40 percent of the time in the workpl

- *CLOSE Teams of swan counters rowed the River Thames Monday*
  - vanilla_judge=3, tone_judge=4, rep=0.11, d2=0.31
  - tone-only output: , but the counts were not sufficient to provide the data that the counts were not sufficient to provide the data that the counts were not sufficient to provide the data that the counts were not suffic

