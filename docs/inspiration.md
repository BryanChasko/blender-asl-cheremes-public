# inspiration

Experiment inspiration, named: this project follows the GenASL
idea of signing avatars for spoken lines — [genai-asl-avatar-generator](https://github.com/aws-samples/genai-asl-avatar-generator)
and [Generative AI-Powered American Sign Language Avatars](https://builder.aws.com/content/2iKJEyPEEqXBbJczm14PdU49dSk/generative-ai-powered-american-sign-language-avatars)
(by Alak Eswaradass, Suresh Poopandi, Rob Koch, published
Jun 27, 2024). The contrast, in plain words: GenASL stitches
pose-estimation avatar videos from ASLLVD; this project authors
chereme clips joint by joint on a rig in Blender and publishes
the procedure per sign.

## what this page is

on 2026-12-04 the owner decided that the muse image outputs in docs/ai-vs-rig (ai-_.webp, fp-_.webp, edit-_.webp, and cmp/cmp-_-ai.webp) are ai generated and project property, so they stay in the repo. they move off the main pages into this page. they are kept as examples of feeding prompts to the meta muse image api (muse-image-1.0) and of its inability to produce asl. the agentic review labelled some of them pass, but by the owner's eye every one fails as asl.

2026-12-11 public hygiene: the ai images themselves were removed from this repo (they are not images of our hosts). the prose, prompts, and verdicts below are kept as a record; the rig stills (host_rig) are kept.

## why rigs

this project builds blender rigs to show, deterministically, a humanish figure with five fingers and two arms performing asl as a reference. the rig is authored joint by joint. the same inputs give the same pose on every render. a rig still fixes palm orientation, handshape, and finger contact instead of sampling them from a model. the rig stills below are that control.

untested idea: in theory, those rig renders could guide open-weight image models through tools like controlnet with stable diffusion to produce signs. that is untested here. no such pipeline has been run in this repo.

## prompts to muse image

model: muse-image-1.0. endpoint: POST https://api.meta.ai/v1/images/generations. the table gives the full prompt sent for each sign, the returned image, and the rig still beside it.

| sign      | prompt                                                                                      | muse image             | rig still                                             | what the reference asks                                                                                                                                        | what the image shows                                                        | verdict |
| --------- | ------------------------------------------------------------------------------------------- | ---------------------- | ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- | ------- |
| thank-you | photorealistic adult woman signing ASL THANK-YOU, hands clearly visible, neutral background | [removed: ai_non_host] | ![rig thank-you](ai-vs-rig/cmp/cmp-thank-you-rig.png) | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/t/thankyou.htm): flat hand, fingertips at lips or chin, palm toward the signer, then forward and down | flat hand at the chin, palm down, no forward-down path                      | FAIL    |
| hello     | photorealistic adult woman signing ASL HELLO, hands clearly visible, neutral background     | [removed: ai_non_host] | ![rig hello](ai-vs-rig/cmp/cmp-hello-rig.png)         | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/h/hello.htm) allows wave latitude; the lexicon pins a B-hand salute at the forehead, palm forward     | open 5-hand held static at forehead height, not the citation salute         | FAIL    |
| yes       | photorealistic adult woman signing ASL YES, hands clearly visible, neutral background       | [removed: ai_non_host] | ![rig yes](ai-vs-rig/cmp/cmp-yes-rig.png)             | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/y/yes.htm): an S fist with a wrist nod                                                                | an S fist at the chest; a still cannot show the nod                         | FAIL    |
| eight     | photorealistic adult woman signing ASL EIGHT, hands clearly visible, neutral background     | [removed: ai_non_host] | ![rig eight](ai-vs-rig/cmp/cmp-eight-rig.png)         | [lifeprint numbers 1-10](https://www.lifeprint.com/asl101/pages-signs/n/numbers1-10.htm): index, ring, and pinky up, middle bent to touch the thumb            | an open V of index and middle, no thumb contact; it reads as a 2            | FAIL    |
| first     | photorealistic adult woman signing ASL FIRST, hands clearly visible, neutral background     | [removed: ai_non_host] | ![rig first](ai-vs-rig/cmp/cmp-first-rig.png)         | [lifeprint](https://www.lifeprint.com/asl101/pages-signs/f/first.htm): many right versions; the general form is index up with a wrist twist                    | index up, palm forward, other fingers curled; a still cannot show the twist | FAIL    |

the earlier agentic review marked yes and first as pass and hello as pass after edits, and this page overrides those labels.

## edits

the edits endpoint took the failed ai image, or a rig still, plus a corrective prompt. all five results fail as asl by the owner's eye.

| result                 | rig still                                             | edit prompt                                                                                                                                                                                                                                                                                                               | verdict |
| ---------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| [removed: ai_non_host] | ![rig thank-you](ai-vs-rig/cmp/cmp-thank-you-rig.png) | Keep the same woman, framing and neutral background. Fix only her signing hand: flat hand at the chin, fingertips touching the chin, palm facing toward her, the ASL sign for thank-you.                                                                                                                                  | FAIL    |
| [removed: ai_non_host] | ![rig thank-you](ai-vs-rig/cmp/cmp-thank-you-rig.png) | Photorealistic adult woman signing ASL thank-you, same pose as the reference: flat hand at the chin, fingertips at the lips, palm facing toward her, neutral background.                                                                                                                                                  | FAIL    |
| [removed: ai_non_host] | ![rig hello](ai-vs-rig/cmp/cmp-hello-rig.png)         | Keep the same woman, framing and neutral background. Fix only her signing hand: B hand, flat hand with fingers together, held at the forehead, palm facing forward, the ASL citation salute for hello.                                                                                                                    | FAIL    |
| [removed: ai_non_host] | ![rig eight](ai-vs-rig/cmp/cmp-eight-rig.png)         | Keep the same woman, framing and neutral background. Fix only her signing hand: index finger up, middle finger bent to touch the thumb, ring finger and pinky extended, the ASL number eight. Not a V shape.                                                                                                              | FAIL    |
| [removed: ai_non_host] | ![rig eight](ai-vs-rig/cmp/cmp-eight-rig.png)         | Keep the same woman, framing and neutral background. Fix only her signing hand, ASL number eight: index finger pointing straight up, ring finger and pinky pointing straight up, middle finger bent down so its tip touches the tip of the thumb forming a closed circle. Three fingers up plus a middle-to-thumb circle. | FAIL    |

## fingerspelling

nine words, one frame each. the prompt shape was: photorealistic american sign language interpreter signing the fingerspelled word WORD, hands clearly visible spelling the letters, mouth open speaking the word, neutral background. references are text links only: [lifeprint fingerspelling](https://www.lifeprint.com/asl101/pages-layout/fingerspelling.htm), the [handshape chart](https://www.lifeprint.com/asl101/pages-layout/handshapes.htm), and [WONDERFUL](https://www.lifeprint.com/asl101/pages-signs/w/wonderful.htm), the one established sign in the set.

| word      | image                  | what the image shows                                             | verdict |
| --------- | ---------------------- | ---------------------------------------------------------------- | ------- |
| AMAZON    | [removed: ai_non_host] | two fingers and a thumb; no A, M, Z, O, or N                     | FAIL    |
| SUMERIAN  | [removed: ai_non_host] | a fist that reads as S, not the word                             | FAIL    |
| HOSTS     | [removed: ai_non_host] | three digits and no H, O, S, or T; the word is burned in as text | FAIL    |
| META      | [removed: ai_non_host] | a D hand; no M, E, T, or A                                       | FAIL    |
| WONDERFUL | [removed: ai_non_host] | a two-handed flourish, not the established sign                  | FAIL    |
| GLIMMER   | [removed: ai_non_host] | a D/P-ish hand; no G, L, I, M, E, or R                           | FAIL    |
| MODEL     | [removed: ai_non_host] | an open B hand; no M, O, D, E, or L                              | FAIL    |
| API       | [removed: ai_non_host] | one fist reads as A, but the figure has three hands              | FAIL    |
| MUSE      | [removed: ai_non_host] | inset M/U/S/E panels read as letters, not fingerspelling         | FAIL    |

## demo poster

prompt (muse-image-1.0, one call): wide video thumbnail, stylized 3D animated woman host signing American Sign Language on a dark stage, glowing caption bar and sound-wave icons beside her, cinematic, title space at top, no text.

[removed: ai_non_host]

verdict: FAIL. the gesture is not a standard asl sign. the index finger points up, the thumb turns in toward the middle finger, and the middle, ring and pinky fingers curl into the palm. owner review against the nearest handshapes:

- L: the index points straight up and the thumb extends straight out at about 90 degrees, palm generally out. the poster thumb angles in toward the index and middle fingers, so it is not a clean L.
- D: the index extends up and the thumb touches the middle, ring and pinky fingers to form a circle. the poster holds the thumb slightly apart, like a pinch or a measuring gesture.
- G and Q: the index and thumb extend roughly parallel, sideways for G and down for Q, palm in or down. the poster index is vertical.

generated art often blends hand positions or invents pointing and pinching poses that look almost like a sign without matching asl handshape formation. that gap is why this project builds rigs.

## what failed

palm orientation: thank-you turns the palm down instead of toward the signer.

handshape: eight comes back as a V that reads as a 2. hello comes back as an open 5-hand instead of a B-hand salute. the fingerspelled words rarely show even one target letter.

finger contact: the edits moved the hand and turned the palm, but two attempts at eight could not close the middle-to-thumb circle.

motion: yes needs a wrist nod, thank-you needs a forward-down arc, first needs a wrist twist, and fingerspelling needs a sequence of letters. a still cannot show movement. the open mouths in the fingerspelling images show speech, not spelling. the rig pipeline authors that motion; the stills here show single frames only.
