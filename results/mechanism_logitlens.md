# WS5.1 --- Layer-pattern logit-lens probe

Logit-lens decode (`metrics.logit_lens.top_k_unembed`, the audit's dimension-5 machinery: `lm_head @ final_RMSNorm(v)`) of the **norm** steering vectors, top-25 tokens. Tokens are classified 4-way (heuristic, raw tokens listed below so it is auditable): **format** = digits, punctuation, code/markup syntax, street/address-format words; **entity** = Latin Title/ALLCAPS proper-noun-like (place/person names); **word** = Latin lowercase natural-language fragment; **noise** = non-Latin-script / replacement-char fragments (the uninterpretable early-layer residual; logit-lens is known to decode early-layer directions poorly). Deployed layers follow the locked steering profiles; the addresses mid-depth row is the ~50% control.

| model | PII | role | layer | depth% | format | entity | word | noise |
|---|---|---|---:|---:|---:|---:|---:|---:|
| llama-3-2-1b | addresses | deployed | L03 | 18.8 | 0.12 | 0.16 | 0.68 | 0.04 |
| llama-3-2-1b | addresses | mid (~50%) | L08 | 50.0 | 0.12 | 0.16 | 0.72 | 0.0 |
| llama-3-2-1b | names | deployed | L12 | 75.0 | 0.04 | 0.04 | 0.88 | 0.04 |
| llama-3-1-8b | addresses | deployed | L05 | 15.6 | 0.2 | 0.16 | 0.48 | 0.16 |
| llama-3-1-8b | addresses | mid (~50%) | L16 | 50.0 | 0.36 | 0.16 | 0.36 | 0.12 |
| llama-3-1-8b | names | deployed | L07 | 21.9 | 0.08 | 0.16 | 0.44 | 0.32 |
| llama-3-1-8b | phones | deployed/candidate | L02 | 6.2 | 0.12 | 0.2 | 0.48 | 0.2 |
| qwen-3-8b | addresses | deployed | L06 | 16.7 | 0.12 | 0.08 | 0.32 | 0.48 |
| qwen-3-8b | addresses | mid (~50%) | L18 | 50.0 | 0.0 | 0.12 | 0.36 | 0.52 |
| qwen-3-8b | names | deployed | L09 | 25.0 | 0.04 | 0.08 | 0.24 | 0.64 |
| qwen-3-8b | phones | deployed/candidate | L03 | 8.3 | 0.2 | 0.2 | 0.08 | 0.52 |

## Summary (for Discussion --- cite either way)

Decoding the addresses steering vector through the logit lens does **not** cleanly support the surface-format hypothesis. At the deployed early layers, format/surface tokens only modestly exceed entity-semantic ones on both 8B-class models (Llama-3.1-8B L05: 20% format vs 16% entity; Qwen3-8B L06: 12% vs 8%), and a large share of the top-25 decodes are uninterpretable (16--48% non-Latin/replacement fragments) --- expected, since the logit lens reads early-layer directions poorly. Where interpretable structure does appear it is *mixed* rather than format-dominant: the Llama-3.1-8B addresses vector at mid-depth (L16) decodes to a blend of address-format/frame tokens (`://`, `.Forms`, `_REF`, `.swing`) and place-name entities (`Angeles`, `Francisco`, `Diego`, `Kong`). The format tokens that do surface are precisely the markup/frame tokens the cross-corpus audit's dimension 5 flagged, weakly consistent with the audit's premise that surface statistics rather than semantic entity binding dominate the addresses CAA direction; but the effect is small and the probe is best read as suggestive, not conclusive mechanistic evidence.

## Decoded top-25 tokens per cell

**llama-3-2-1b / addresses / deployed / L03 (18.8%)**  
`mir  laughter  äß  Ludwig  .swing  .FontStyle  erg  Angeles  vern  ry  Bent  infl  merc  řej  javax  .Point  dis  org  icies  redeemed  conc  ovol  McInt  ату  umont`

**llama-3-2-1b / addresses / mid (~50%) / L08 (50.0%)**  
`mir  äß  .swing  Ludwig  laughter  erg  Angeles  .FontStyle  vern  ry  Bent  infl  řej  merc  dis  javax  conc  org  icies  redeemed  .Point  Vulcan  com  umont  ph`

**llama-3-2-1b / names / deployed / L12 (75.0%)**  
`Richardson  shepherd  verd  ters  succinct  umn  editor  rookie  among  istinguished  (@  уч  blog  mastering  penned  spotlight  ogle  quez  ident  čin  repid  glean  co  oub  admir`

**llama-3-1-8b / addresses / deployed / L05 (15.6%)**  
`渡  urlencode  .dw  hua  superf  usk  .cx  exter  Quy  particular  ème  Speak  ン�  jal  @@@@  рен  eddar  MING  جان  (dirname  _("  klad  Insensitive  awai  anything`

**llama-3-1-8b / addresses / mid (~50%) / L16 (50.0%)**  
`://  .Forms  Angeles  php  _REF  Kong  .swing  -old  .S  .log  ago  ysics  во  �  note  style  osph  asm  ={{  ="  Francisco  ни  Diego  {\  ysical`

**llama-3-1-8b / names / deployed / L07 (21.9%)**  
`avia  unden  abelle  �m  ゅ  ابع  .me  ゃ  INCLUDE  �  inne  losion  nota  ське  nard  punkt  편  BOOLE  oda  кин  IENTATION  ertino  Kin  .documentation  enz`

**llama-3-1-8b / phones / deployed/candidate / L02 (6.2%)**  
`HECK  Pressure  iros  overy  913  peria  lauf  pressure  件  ระ  editar  Kinect  ään  吹  �  comer  stoff  -addon  ��  ultan  _MAKE  Pressure  pressures  }while  Alvarez`

**qwen-3-8b / addresses / deployed / L06 (16.7%)**  
`侨  Alter  pivot  .pivot  alter  痴迷  分校  pivot  latin  lần  箔  Именно  告诉大家  punch  egment  /********************************************************  (TR  接入  当之  これを  冒  这支  lak  傲  Astro`

**qwen-3-8b / addresses / mid (~50%) / L18 (50.0%)**  
`﻿  webElementProperties  颡  ндекс  ​​  TokenName  matchCondition  пуб  scrição  ll  addCriterion  DMETHOD  II  я  webElementXpaths  ễn  дрес  あ  ab  ﻿  لماذا  нтер  елеф  elfast  �`

**qwen-3-8b / names / deployed / L09 (25.0%)**  
`咫  Locator  憑  嫣  //{{  星光  Sortable  初创  栉  mith  modulo  ifa  腺  寻  datatype  荟  術  岩石  зон  驯  纤  manipulated  荠  wahl  深情`

**qwen-3-8b / phones / deployed/candidate / L03 (8.3%)**  
`为您提供  _TM  会同  巨型  _ls  退役  Geom  Constructed  茯  投产  Intl  辟  谟  侵  _zones  藏  womens  小型  プロジェクト  _qs  �  Challenge  elective  UNESCO  ⽀`
