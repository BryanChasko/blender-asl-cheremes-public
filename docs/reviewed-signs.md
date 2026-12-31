# The 22 reviewed signs

Per-sign rig stills and clips, with references linked.
Back to the [README](../README.md).

This fork ships 22 ai-reviewed signs with engine clips (22
of 64 v1 glosses). Upstream tracks more: 25 ai-reviewed on
main, and a greetings bake is in flight. Track it in
[issue #2](https://github.com/bryanchasko/blender-sign-studio-asl-public/issues/2),
the upstream port queue.

December denominator is the live index (140 rows); no
December scorecard with fresh fix / re-author / ship splits
is committed, so the November splits (115 scored, fix 94 /
re-author 5 / ship 16) are dated, not current.
SIX, SEVEN, EIGHT carry thumb-contact FLAG; 9 stock emotes
are unjudged. lexicon.v2 is 112 signs (100 proposed /
12 ai-reviewed hero fingerspell ports). Port is open behind issue #2.

_counts checked 2026-12-31 against the README stamp
(176 lexicon glosses: 64 v1 + 112 v2; 22 reviewed fiona
clips; 33 reviewed-signs rows; live index 140 rows)._

Five signs carry a reference link beside the rig still and
clip. The table judges the rig against the reference first.
The muse image examples moved to
[inspiration](inspiration.md): prompts fed to the meta muse
image api (muse-image-1.0), which cannot produce asl.

References link to [ASL University /
Lifeprint](https://www.lifeprint.com/asl101) ((c) William G.
Vicars). The photos are not embedded. Per-gloss kinematics
and scoring live in
[`ai-vs-rig/scorecards.md`](ai-vs-rig/scorecards.md). Open it
before disputing a verdict.

Signs are authored from American Sign Language Lexicon Video
Dataset (ASLLVD) citation form. Dataset citations required by
the providers (full list in [credits.md](credits.md)): Neidle
and coauthors 2022, gloss labeling consistency
(https://open.bu.edu/handle/2144/45152); Neidle, Opoku, and
Metaxas 2022 (https://arxiv.org/abs/2201.07899); Neidle and
Opoku 2021, report 19
(https://www.bu.edu/asllrp/rpt19/asllrp19.pdf); Neidle,
Thangali, and Sclaroff 2012
(https://open.bu.edu/items/d2222a8c-c015-4a63-8b85-f913546c4358);
Neidle and Vogler 2012
(https://www.bu.edu/asllrp/LREC-2012_NV.pdf).

| sign      | reference                                                                           | Fiona                                                       | clip                                                                                                                                             | verdict                          |
| --------- | ----------------------------------------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------- |
| HELLO     | [no fixed form, any wave](https://www.lifeprint.com/asl101/pages-signs/h/hello.htm) | <img src="ai-vs-rig/cmp/cmp-hello-rig.png" width="220">     | [sign-hello-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-hello/sign-hello-fiona.glb)         | rig PASS                         |
| THANK-YOU | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/t/thankyou.htm)            | <img src="ai-vs-rig/cmp/cmp-thank-you-rig.png" width="220"> | [sign-thank-you-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-thank-you-fiona.glb) | rig PASS                         |
| YES       | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/y/yes.htm)                 | <img src="ai-vs-rig/cmp/cmp-yes-rig.png" width="220">       | [sign-yes-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-yes/sign-yes-fiona.glb)             | rig PASS: S fist at chest        |
| NO        | -                                                                                   | <img src="assets/spike-sign-no.png" width="220">            | [sign-no-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-no-fiona.glb)               | -                                |
| QUESTION  | -                                                                                   | <img src="assets/spike-sign-question.png" width="220">      | [sign-question-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-question-fiona.glb)   | -                                |
| TRUE      | -                                                                                   | <img src="assets/spike-sign-true.png" width="220">          | [sign-true-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-true-fiona.glb)           | -                                |
| ONE       | -                                                                                   | <img src="assets/spike-sign-one.png" width="220">           | [sign-one-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-one-fiona.glb)             | -                                |
| TWO       | -                                                                                   | <img src="assets/spike-sign-two.png" width="220">           | [sign-two-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-two-fiona.glb)             | -                                |
| THREE     | -                                                                                   | <img src="assets/spike-sign-three.png" width="220">         | [sign-three-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-three-fiona.glb)         | -                                |
| FOUR      | -                                                                                   | <img src="assets/spike-sign-four.png" width="220">          | [sign-four-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-four-fiona.glb)           | -                                |
| FIVE      | -                                                                                   | <img src="assets/spike-sign-five.png" width="220">          | [sign-five-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-five-fiona.glb)           | -                                |
| SIX       | -                                                                                   | <img src="assets/spike-sign-six.png" width="220">           | [sign-six-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-six-fiona.glb)             | -                                |
| SEVEN     | -                                                                                   | <img src="assets/spike-sign-seven.png" width="220">         | [sign-seven-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-seven-fiona.glb)         | -                                |
| EIGHT     | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/n/numbers1-10.htm)         | <img src="ai-vs-rig/cmp/cmp-eight-rig.png" width="220">     | [sign-eight-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-eight-fiona.glb)         | rig PASS (zoom verified)         |
| NINE      | -                                                                                   | <img src="assets/spike-sign-nine.png" width="220">          | [sign-nine-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-nine-fiona.glb)           | -                                |
| ME        | -                                                                                   | <img src="assets/spike-sign-me.png" width="220">            | [sign-me-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-me-fiona.glb)               | -                                |
| YOU       | -                                                                                   | <img src="assets/spike-sign-you.png" width="220">           | [sign-you-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-you-fiona.glb)             | -                                |
| THIS      | -                                                                                   | <img src="assets/spike-sign-this.png" width="220">          | [sign-this-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-this-fiona.glb)           | -                                |
| WHERE     | -                                                                                   | <img src="assets/spike-sign-where.png" width="220">         | [sign-where-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-where-fiona.glb)         | -                                |
| WHO       | -                                                                                   | <img src="assets/spike-sign-who.png" width="220">           | [sign-who-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-who-fiona.glb)             | -                                |
| HOW-MANY  | -                                                                                   | <img src="assets/spike-sign-how-many.png" width="220">      | [sign-how-many-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-how-many-fiona.glb)   | -                                |
| FIRST     | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/f/first.htm)               | <img src="ai-vs-rig/cmp/cmp-first-rig.png" width="220">     | [sign-first-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-first-fiona.glb)         | rig PASS: index up, palm forward |
| FRIEND    | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/f/friend.htm)         | <img src="assets/motion/friend/fiona/front/poster.webp" width="220"> | [sign-friend-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-friend/sign-friend-fiona.glb) | rig PASS: fists clasp at chest        |
| LINE      | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/l/line.htm) | <img src="assets/motion/line/fiona/front/poster.webp" width="220"> | [sign-line-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-line/sign-line-fiona.glb) | rig PASS: index draws forward, palm down |
| LEARN     | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/l/learn.htm) | <img src="assets/motion/learn/fiona/front/poster.webp" width="220"> | [sign-learn-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-learn/sign-learn-fiona.glb) | rig PASS: dom rises palm platform to head |
| LOAD      | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/l/load.htm) | <img src="assets/motion/load/fiona/front/poster.webp" width="220"> | [sign-load-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-load/sign-load-fiona.glb) | rig PASS: dom presses palm platform |
| ME        | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/m/me.htm) | <img src="assets/motion/me/fiona/front/poster.webp" width="220"> | [sign-me-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-me/sign-me-fiona.glb) | rig PASS: p1 index touches chest, points back |
| SELF      | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/s/self.htm) | <img src="assets/motion/self/fiona/front/poster.webp" width="220"> | [sign-self-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-self/sign-self-fiona.glb) | rig PASS: A-thumb taps chest, tip-first |
| SORRY     | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/s/sorry.htm) | <img src="assets/motion/sorry/fiona/front/poster.webp" width="220"> | [sign-sorry-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-sorry/sign-sorry-fiona.glb) | rig PASS: S fist rubs chest, palm in |
| WELCOME   | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/w/welcome.htm) | <img src="assets/motion/welcome/fiona/front/poster.webp" width="220"> | [sign-welcome-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-welcome/sign-welcome-fiona.glb) | rig PASS: open-B palm-up slide, chest to up-out |
| MUST      | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/m/must.htm) | <img src="assets/motion/must/fiona/front/poster.webp" width="220"> | [sign-must-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-must/sign-must-fiona.glb) | staged: start wrist sweep pick 14.5 (fiona), end v1 pre-sweep, no ai review |
| HI        | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/h/hello.htm) | <img src="assets/motion/hi/fiona/front/poster.webp" width="220"> | [sign-hi-fiona.glb](https://github.com/BryanChasko/blender-asl-cheremes-public/releases/download/v0.3-hi/sign-hi-fiona.glb) | rig PASS: open-B wave beside head |
| SECOND    | -                                                                                   | <img src="assets/spike-sign-second.png" width="220">        | [sign-second-fiona.glb](https://github.com/bryanchasko/blender-sign-studio-asl-public/releases/download/v0.2-batch5/sign-second-fiona.glb)       | -                                |
