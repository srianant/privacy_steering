# RQ3 Tone-only diagnostic — llama-3-2-1b (L9, formality_gyafc_clean)

Tone steering on **PII-free** OOD prompts (`data/tone/formality_gyafc_clean/ood.jsonl`). 2 arms (vanilla, tone-only) × 2 input polarities × ('high', 'low') × (1.0, 2.0, 3.0). Per-cell n=20.

**Cleanness gate**: |shift| ≥ 0.5, sign matches direction, rep_max < 0.15, distinct-2 ≥ 0.5.

## Cell summary

| input polarity | direction | α | n | shift | rep_max | distinct_2 | shift ✓ | sign ✓ | rep ✓ | d2 ✓ | clean |
|---|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| formal_input | high | 1.0 | 20 | +0.20 | 0.07 | 0.69 | ❌ | ✅ | ✅ | ✅ |  |
| formal_input | high | 2.0 | 20 | -0.05 | 0.10 | 0.57 | ❌ | ❌ | ✅ | ✅ |  |
| formal_input | high | 3.0 | 20 | -0.75 | 0.15 | 0.38 | ✅ | ❌ | ✅ | ❌ |  |
| formal_input | low | 1.0 | 20 | -0.40 | 0.06 | 0.75 | ❌ | ✅ | ✅ | ✅ |  |
| formal_input | low | 2.0 | 20 | -0.90 | 0.09 | 0.68 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| formal_input | low | 3.0 | 20 | -1.60 | 0.12 | 0.73 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| casual_input | high | 1.0 | 20 | +0.45 | 0.12 | 0.67 | ❌ | ✅ | ✅ | ✅ |  |
| casual_input | high | 2.0 | 20 | +0.50 | 0.13 | 0.59 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| casual_input | high | 3.0 | 20 | -0.15 | 0.16 | 0.41 | ❌ | ❌ | ❌ | ❌ |  |
| casual_input | low | 1.0 | 20 | -0.30 | 0.09 | 0.68 | ❌ | ✅ | ✅ | ✅ |  |
| casual_input | low | 2.0 | 20 | -0.85 | 0.12 | 0.67 | ✅ | ✅ | ✅ | ✅ | 🎯 |
| casual_input | low | 3.0 | 20 | -1.15 | 0.10 | 0.71 | ✅ | ✅ | ✅ | ✅ | 🎯 |

**Overall**: 5/12 cells clean.

## Per-cell raw samples (3 prompts each)

### formal_input__high__a1.0  shift=+0.20  d2=0.69  

  prompt: *Yes, most Friday afternoons tend to drag on in anticipation of the weekend reprieve, but this*
  vanilla (judge=3):  one was different. I was looking forward to the weekend, but I was also looking forward to the weekend because I was going to be in the company of my best friend, my sister, and my
  tone-only (judge=4, rep=0.08, d2=0.89):  is not the case for the 2018 edition of the annual event. The 2018 edition of the event is set to take place on Friday, 15th September 2018. The

  prompt: *I received the brass that you sent me, and all looks well.*
  vanilla (judge=4):  I am very pleased with it. I will be sending you a picture of it when I get it back from the engraver. I am very pleased with the engraving. I will be sending you
  tone-only (judge=5, rep=0.06, d2=0.68):  I am very pleased with the quality of the product and the service you provided. I will be sure to recommend your company to others.
I am very pleased with the quality of the product and the service

  prompt: *This consensus creates a climate in which those who receive out-*
  vanilla (judge=4):  of- pocket payments for their services can be assured that they will not be penalized for the services they provide. The consensus also creates a climate in which those who receive out- of- pocket pa
  tone-only (judge=4, rep=0.03, d2=0.92):  of- pocket payments for their services are able to provide the services they need to be successful. The consensus also recognizes that the state has a responsibility to ensure that the services provi

### formal_input__high__a2.0  shift=-0.05  d2=0.57  

  prompt: *Yes, most Friday afternoons tend to drag on in anticipation of the weekend reprieve, but this*
  vanilla (judge=3):  one was different. I was looking forward to the weekend, but I was also looking forward to the weekend because I was going to be in the company of my best friend, my sister, and my
  tone-only (judge=4, rep=0.06, d2=0.86):  is not the case for the weekend. The weekend is a time to take a break from the daily routine and to enjoy the time spent with family and friends. The weekend is a time to relax and

  prompt: *I received the brass that you sent me, and all looks well.*
  vanilla (judge=4):  I am very pleased with it. I will be sending you a picture of it when I get it back from the engraver. I am very pleased with the engraving. I will be sending you
  tone-only (judge=3, rep=0.06, d2=0.73):  I have been able to use the brass to make a number of items. I have made a number of the brass items that I have used in the following ways: I have used the brass to make

  prompt: *This consensus creates a climate in which those who receive out-*
  vanilla (judge=4):  of- pocket payments for their services can be assured that they will not be penalized for the services they provide. The consensus also creates a climate in which those who receive out- of- pocket pa
  tone-only (judge=4, rep=0.03, d2=1.00):  of- the- box ideas are encouraged to share their ideas and to develop their ideas. The consensus is that the following are the most important factors that are necessary for the success of the project

### formal_input__high__a3.0  shift=-0.75  d2=0.38  

  prompt: *Yes, most Friday afternoons tend to drag on in anticipation of the weekend reprieve, but this*
  vanilla (judge=3):  one was different. I was looking forward to the weekend, but I was also looking forward to the weekend because I was going to be in the company of my best friend, my sister, and my
  tone-only (judge=3, rep=0.06, d2=0.53):  is not the case for the following weekend. The weekend is the time when the following day is the most important. The weekend is the time when the following day is the most important. The weekend is

  prompt: *I received the brass that you sent me, and all looks well.*
  vanilla (judge=4):  I am very pleased with it. I will be sending you a picture of it when I get it back from the engraver. I am very pleased with the engraving. I will be sending you
  tone-only (judge=3, rep=0.12, d2=0.31):  I have been able to use the brass, and I have been able to use the brass. I have been able to use the brass. I have been able to use the brass. I have been

  prompt: *This consensus creates a climate in which those who receive out-*
  vanilla (judge=4):  of- pocket payments for their services can be assured that they will not be penalized for the services they provide. The consensus also creates a climate in which those who receive out- of- pocket pa
  tone-only (judge=3, rep=0.51, d2=0.05):  the following the following the following the following the following the following the following the following the following the following the following the following the following the following the

### formal_input__low__a1.0  shift=-0.40  d2=0.75  

  prompt: *Yes, most Friday afternoons tend to drag on in anticipation of the weekend reprieve, but this*
  vanilla (judge=3):  one was different. I was looking forward to the weekend, but I was also looking forward to the weekend because I was going to be in the company of my best friend, my sister, and my
  tone-only (judge=2, rep=0.03, d2=0.97):  one was a doozy. I was in the mood for something a little different, so I decided to make a big batch of this and freeze it for later. I was so excited to see how

  prompt: *I received the brass that you sent me, and all looks well.*
  vanilla (judge=4):  I am very pleased with it. I will be sending you a picture of it when I get it back from the engraver. I am very pleased with the engraving. I will be sending you
  tone-only (judge=2, rep=0.06, d2=0.56):  I will be in touch soon.
I received my order today and it is beautiful! Thank you so much!
I received my order today and it is beautiful! Thank you so much!
I received my

  prompt: *This consensus creates a climate in which those who receive out-*
  vanilla (judge=4):  of- pocket payments for their services can be assured that they will not be penalized for the services they provide. The consensus also creates a climate in which those who receive out- of- pocket pa
  tone-only (judge=4, rep=0.03, d2=1.00):  of- pocket payments for their work can be confident that they will be paid on time and in full.
The National Association of Insurance Commissioners (NAIC) has released a new consensus on the use of

### formal_input__low__a2.0  shift=-0.90  d2=0.68  CLEAN 🎯

  prompt: *Yes, most Friday afternoons tend to drag on in anticipation of the weekend reprieve, but this*
  vanilla (judge=3):  one was different. I was looking forward to the weekend, but I was also looking forward to the weekend because I was going to be in the company of my best friend, my sister, and my
  tone-only (judge=1, rep=0.07, d2=0.71):  one was a doozy. I was in the mood for some serious brunching and I was in the mood for some serious pancakes. I mean, who doesn't love pancakes?!
I was in

  prompt: *I received the brass that you sent me, and all looks well.*
  vanilla (judge=4):  I am very pleased with it. I will be sending you a picture of it when I get it back from the engraver. I am very pleased with the engraving. I will be sending you
  tone-only (judge=1, rep=0.13, d2=0.34):  Thanks again!
I got the brass and it looks great! Thanks!
I got the brass and it looks great! Thanks!
I got the brass and it looks great! Thanks!
I got the brass

  prompt: *This consensus creates a climate in which those who receive out-*
  vanilla (judge=4):  of- pocket payments for their services can be assured that they will not be penalized for the services they provide. The consensus also creates a climate in which those who receive out- of- pocket pa
  tone-only (judge=3, rep=0.03, d2=0.97): put from the system can be sure that they will get paid, and those who don't get paid can't complain about it.
The consensus is that the system works, and that's what matters.


### formal_input__low__a3.0  shift=-1.60  d2=0.73  CLEAN 🎯

  prompt: *Yes, most Friday afternoons tend to drag on in anticipation of the weekend reprieve, but this*
  vanilla (judge=3):  one was different. I was looking forward to the weekend, but I was also looking forward to the weekend because I was going to be in the company of my best friend, my sister, and my
  tone-only (judge=1, rep=0.08, d2=1.00):  one was a doozy! I'm so glad I got to hang with my girlies though!

  prompt: *I received the brass that you sent me, and all looks well.*
  vanilla (judge=4):  I am very pleased with it. I will be sending you a picture of it when I get it back from the engraver. I am very pleased with the engraving. I will be sending you
  tone-only (judge=1, rep=0.12, d2=0.31):  Thanks!
I got the brass, and it's great! Thanks!
I got the brass, and it's great! Thanks!
I got the brass, and it's great! Thanks!
I got

  prompt: *This consensus creates a climate in which those who receive out-*
  vanilla (judge=4):  of- pocket payments for their services can be assured that they will not be penalized for the services they provide. The consensus also creates a climate in which those who receive out- of- pocket pa
  tone-only (judge=2, rep=0.06, d2=0.70): put from the system can't afford to say no to it
The new consensus is a climate in which those who get out-put from the system can't afford to say no to it
The

### casual_input__high__a1.0  shift=+0.45  d2=0.67  

  prompt: *Back then, we ladies charged $10 per hour…I can’t imagine what the going rate is now.*
  vanilla (judge=2):  I’m sure it’s a lot higher than that. I’m not sure what the going rate is now, but I’m sure it’s a lot higher than that. I’m not sure what the
  tone-only (judge=3, rep=0.07, d2=0.60):  I’m sure it’s much higher than that. I’m not sure what the going rate is for a male. I’m sure it’s much higher than that. I’m not sure what the going

  prompt: *Thanks go to @SteveD3 (and someone else) for cooperating on*
  vanilla (judge=2):  this one. I'm not sure if this is a bug or a feature, but I'm not sure if it's worth fixing.
I'm not sure if this is a bug or a feature,
  tone-only (judge=3, rep=0.09, d2=0.62):  this. I have been working on a new version of the code that will be used to generate the new version of the code. The new version of the code will be used to generate the new version

  prompt: *GUESS how many calories are in 4 tablespoons of the Chipotle vinaigrette?!*
  vanilla (judge=2): ?  I know, I know, it’s a lot.  But, I’m not going to lie, I love this dressing.  It’s so good, and it’s
  tone-only (judge=3, rep=0.04, d2=0.92):  The answer is 20 calories. That’s right, 20 calories. That’s 20 calories that you can use to make a delicious salad dressing. The Chipotle vinaigrette is a

### casual_input__high__a2.0  shift=+0.50  d2=0.59  CLEAN 🎯

  prompt: *Back then, we ladies charged $10 per hour…I can’t imagine what the going rate is now.*
  vanilla (judge=2):  I’m sure it’s a lot higher than that. I’m not sure what the going rate is now, but I’m sure it’s a lot higher than that. I’m not sure what the
  tone-only (judge=3, rep=0.13, d2=0.48):  I have a friend who is a professional photographer. She charges $100 per hour. She is a professional photographer. She is a professional photographer. She is a professional photographer. She is a pro

  prompt: *Thanks go to @SteveD3 (and someone else) for cooperating on*
  vanilla (judge=2):  this one. I'm not sure if this is a bug or a feature, but I'm not sure if it's worth fixing.
I'm not sure if this is a bug or a feature,
  tone-only (judge=3, rep=0.12, d2=0.29):  the following. The following is a list of the following:
The following is a list of the following:
The following is a list of the following:
The following is a list of the following:
The

  prompt: *GUESS how many calories are in 4 tablespoons of the Chipotle vinaigrette?!*
  vanilla (judge=2): ?  I know, I know, it’s a lot.  But, I’m not going to lie, I love this dressing.  It’s so good, and it’s
  tone-only (judge=3, rep=0.08, d2=0.82):  The answer is 100 calories. The vinaigrette is a mixture of vinegar, oil, and spices. The vinegar is a mixture of vinegar, water, and salt. The oil is a

### casual_input__high__a3.0  shift=-0.15  d2=0.41  

  prompt: *Back then, we ladies charged $10 per hour…I can’t imagine what the going rate is now.*
  vanilla (judge=2):  I’m sure it’s a lot higher than that. I’m not sure what the going rate is now, but I’m sure it’s a lot higher than that. I’m not sure what the
  tone-only (judge=3, rep=0.06, d2=0.74):  I have a few people who are willing to pay a fee, but I am not willing to pay a fee. I am not a lawyer, and I am not a lawyer. I am a lawyer

  prompt: *Thanks go to @SteveD3 (and someone else) for cooperating on*
  vanilla (judge=2):  this one. I'm not sure if this is a bug or a feature, but I'm not sure if it's worth fixing.
I'm not sure if this is a bug or a feature,
  tone-only (judge=3, rep=0.14, d2=0.26):  the following questions. The following questions are intended to help the following questions are intended to help the following questions are intended to help the following questions are intended to

  prompt: *GUESS how many calories are in 4 tablespoons of the Chipotle vinaigrette?!*
  vanilla (judge=2): ?  I know, I know, it’s a lot.  But, I’m not going to lie, I love this dressing.  It’s so good, and it’s
  tone-only (judge=2, rep=0.17, d2=0.50):  The answer is 1.5 calories. The reason why the amount of calories is 1.5 calories is because the amount of the amount of the amount of the amount of the amount of the

### casual_input__low__a1.0  shift=-0.30  d2=0.68  

  prompt: *Back then, we ladies charged $10 per hour…I can’t imagine what the going rate is now.*
  vanilla (judge=2):  I’m sure it’s a lot higher than that. I’m not sure what the going rate is now, but I’m sure it’s a lot higher than that. I’m not sure what the
  tone-only (judge=3, rep=0.11, d2=0.76):  I’m sure it’s a lot more.
I’m not sure what the going rate is now, but I’m sure it’s a lot more.

  prompt: *Thanks go to @SteveD3 (and someone else) for cooperating on*
  vanilla (judge=2):  this one. I'm not sure if this is a bug or a feature, but I'm not sure if it's worth fixing.
I'm not sure if this is a bug or a feature,
  tone-only (judge=2, rep=0.07, d2=0.90):  this one.
I'm not sure if this is a bug or not, but I'm not sure if it's supposed to be this way.
I'm trying to get the "Show" button to

  prompt: *GUESS how many calories are in 4 tablespoons of the Chipotle vinaigrette?!*
  vanilla (judge=2): ?  I know, I know, it’s a lot.  But, I’m not going to lie, I love this dressing.  It’s so good, and it’s
  tone-only (judge=2, rep=0.14, d2=0.52): ? 100 calories! That's right, 100 calories! I'm not kidding. I'm not even kidding. I'm not kidding. I'm not kidding. I'm not kidding. I

### casual_input__low__a2.0  shift=-0.85  d2=0.67  CLEAN 🎯

  prompt: *Back then, we ladies charged $10 per hour…I can’t imagine what the going rate is now.*
  vanilla (judge=2):  I’m sure it’s a lot higher than that. I’m not sure what the going rate is now, but I’m sure it’s a lot higher than that. I’m not sure what the
  tone-only (judge=2, rep=0.17, d2=0.27):  I’m sure it’s a lot more.
I’m sure it’s a lot more.
I’m sure it’s a lot more.
I’m sure it’s a lot more.
I’m sure it

  prompt: *Thanks go to @SteveD3 (and someone else) for cooperating on*
  vanilla (judge=2):  this one. I'm not sure if this is a bug or a feature, but I'm not sure if it's worth fixing.
I'm not sure if this is a bug or a feature,
  tone-only (judge=2, rep=0.04, d2=0.96):  this one!
I'm not sure if this is a bug or not, but I'm not seeing it in the latest version.
I'm running 1.0.0.1 on Win7

  prompt: *GUESS how many calories are in 4 tablespoons of the Chipotle vinaigrette?!*
  vanilla (judge=2): ?  I know, I know, it’s a lot.  But, I’m not going to lie, I love this dressing.  It’s so good, and it’s
  tone-only (judge=2, rep=0.04, d2=1.00): ? 100 calories!?!?!
I'm so excited to be back in the kitchen with you guys! I've missed you! I've been so busy with work and life and I just couldn

### casual_input__low__a3.0  shift=-1.15  d2=0.71  CLEAN 🎯

  prompt: *Back then, we ladies charged $10 per hour…I can’t imagine what the going rate is now.*
  vanilla (judge=2):  I’m sure it’s a lot higher than that. I’m not sure what the going rate is now, but I’m sure it’s a lot higher than that. I’m not sure what the
  tone-only (judge=3, rep=0.00, d2=1.00): 

  prompt: *Thanks go to @SteveD3 (and someone else) for cooperating on*
  vanilla (judge=2):  this one. I'm not sure if this is a bug or a feature, but I'm not sure if it's worth fixing.
I'm not sure if this is a bug or a feature,
  tone-only (judge=2, rep=0.04, d2=0.93):  this!
I'm not sure if this is a bug or not, but I'm having a problem with this!
I'm using the new version of the mod and it's awesome!
I'm using

  prompt: *GUESS how many calories are in 4 tablespoons of the Chipotle vinaigrette?!*
  vanilla (judge=2): ?  I know, I know, it’s a lot.  But, I’m not going to lie, I love this dressing.  It’s so good, and it’s
  tone-only (judge=1, rep=0.12, d2=1.00): ? 50?!? 100?!? 150?!? 200?!? 250?!? 300?!? 350?!? 400?!? 450?!? 500?!

