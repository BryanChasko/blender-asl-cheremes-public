# blender asl cheremes

this repo is an asl sign dictionary and the pipeline that builds signing hosts: author a sign in blender, export it as a glb action, and play it on a host in babylon.js. it targets game characters, tutors, and vtubers on the amazon sumerian hosts sdk. the two lexicons hold 176 glosses, 64 v1 and 112 v2. 22 v1 signs have reviewed engine clips and the other 42 v1 signs are unscored drafts, tracked in [docs/reviewed-signs.md](docs/reviewed-signs.md) (33-row table). the clips are starting references, not final asl, and need review before use.

<picture>
  <source srcset="assets/motion/friend/fiona/front/motion.webp" type="image/webp">
  <img src="assets/motion/friend/fiona/front/poster.webp" width="100%" alt="Still frame: the host fiona signing friend, front view">
</picture>
_poster frame of the host fiona signing friend, front view, from the motion gallery._

| ![cristine full body](docs/assets/lineup-cristine-full-body.png) | ![fiona full body](docs/assets/lineup-fiona-full-body.png) | ![fiona signing torso](docs/assets/lineup-fiona-signing-torso.png) |
| --- | --- | --- |
_the two host rigs full body, plus fiona in the signing torso framing. rendered headless with `scripts/blender/render_host_shots.py`._


## requirements and a rig

you need blender 5.2 lts, python 3 and a host rig.

```bash
mkdir -p ~/opt && cd ~/opt
curl -sSO https://download.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz
tar xf blender-5.2.3-linux-x64.tar.xz
ln -sfn ~/opt/blender-5.2.3-linux-x64/blender ~/.local/bin/blender-5.2
export PATH="$HOME/.local/bin:$PATH"
blender-5.2 --version   # Blender 5.2.3 LTS
```

the rigs come from [aws-samples/amazon-sumerian-hosts](https://github.com/aws-samples/amazon-sumerian-hosts)
(branch `mainline2.0`), under
`packages/demos-babylon/src/character-assets/characters/adult_female/fiona/`.
take the whole folder: the `.gltf`, its `.bin` and `textures/`. the scripts
read `.glb`, so import the `.gltf` in blender and export it as `<id>.glb`. a sibling
`sumerian-hosts` checkout holds the same rigs at `fixtures/hosts/<id>/<id>.glb`
(fiona, cristine, grace, maya, jay, luke, preston, wes, alien).

![imported fiona rig in the blender window](docs/assets/gui-step1-imported.png)
_the imported fiona rig in the blender window, first of three gui steps._


the experiment takes its inspiration from GenASL — the
[genai-asl-avatar-generator](https://github.com/aws-samples/genai-asl-avatar-generator)
and [Generative AI-Powered American Sign Language Avatars](https://builder.aws.com/content/2iKJEyPEEqXBbJczm14PdU49dSk/generative-ai-powered-american-sign-language-avatars)
(by Alak Eswaradass, Suresh Poopandi, Rob Koch, published Jun 27,
2024). the contrast, in plain words: GenASL stitches
pose-estimation avatar videos from ASLLVD; this project authors
chereme clips joint by joint on a rig in Blender and publishes
the procedure per sign. see [docs/inspiration.md](docs/inspiration.md).

the render and export scripts find a rig as `RIG_DIR/<id>/<id>.glb` from the `RIG_DIR`
variable and a `--rig <id>` flag:

```bash
export RIG_DIR=/path/to/rig-root   # the folder that holds fiona/, cristine/, ...
```

rig license terms are not confirmed yet; see
[docs/asset-licensing.md](docs/asset-licensing.md) before you ship a rig.

## how a sign is built

a sign is built from cheremes, the smallest contrastive parts of a sign. this repo authors four kinds:

- handshape: which fingers extend and how the rest fold. the joint angles live in `scripts/spike-finger-articulation/pose_handshapes.py`.
- location: where the sign happens, such as chin, forehead, chest, or mouth.
- movement: the path the hand travels, such as the forward-down arc of thank-you.
- palm orientation: which way the palm faces. presets cover nearly every case.

| ![handshape a](docs/assets/spike-hand-a.png) | ![handshape b](docs/assets/spike-hand-b.png) | ![handshape f](docs/assets/spike-hand-f.png) |
| --- | --- | --- |
_three handshapes from the pose tables: a, b, f._

| ![hello at the forehead](docs/assets/location-sign-hello.png) | ![thank-you at the chin](docs/assets/spike-sign-thank-you.png) | ![me at the chest](docs/assets/location-sign-me.png) |
| --- | --- | --- |
_three locations: hello at the forehead, thank-you at the chin, me at the chest._

| ![thank-you arc frame 1](docs/assets/sign-thank-you-move/frame_0001.png) | ![thank-you arc frame 24](docs/assets/sign-thank-you-move/frame_0024.png) | ![thank-you arc frame 48](docs/assets/sign-thank-you-move/frame_0048.png) |
| --- | --- | --- |
_one movement, three frames: the forward-down arc of thank-you._


start and end arm poses live in the pose tables in `scripts/blender/render_host_shots.py`. author in blender, render a still, and compare it with the dictionary citation before exporting.

| ![step 1 imported](docs/assets/gui-step1-imported.png) | ![step 2 posed](docs/assets/gui-step2-posed.png) | ![step 3 playing](docs/assets/gui-step3-playing.png) |
| --- | --- | --- |
_author in blender: imported, posed, playing._

| ![thank-you start hold](docs/assets/spike-sign-thank-you.png) | ![thank-you end hold](docs/assets/spike-sign-thank-you-end.png) | ![thank-you mid-arc](docs/assets/sign-thank-you-move/frame_0024.png) |
| --- | --- | --- |
_the export is one glb action: start hold, end hold, and the arc between._

| ![stance rest](docs/assets/posture-transition/side-rest.png) | ![stance ready](docs/assets/posture-transition/side-ready.png) | ![stance active](docs/assets/posture-transition/side-active.png) |
| --- | --- | --- |
_the stance underneath every sign: rest, ready, active._

| ![camera on hands](docs/assets/cam-hands.png) | ![camera on torso](docs/assets/cam-torso.png) |
| --- | --- |
_framing for the citation still: hands, then torso._




```bash
# render the citation still
blender-5.2 -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/render_host_shots.py -- \
  --out-dir out --shot sign-thank-you --rig fiona

# export the 72-frame engine clip
blender-5.2 -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/export_sign_clip.py -- \
  --sign thank-you --rig fiona --out out/sign-thank-you-fiona.glb
```

the export is one glb action: bone angles over 72 frames at 24 fps. babylon.js retargets it onto the host skeleton and bakes it additive. at runtime each sign is one clip on that skeleton, queued beside gestures and played on the same clock as speech and visemes. one host line plays spoken, captioned, and signed together.

worked pose examples are in [docs/sign-clip-production-procedure.md](docs/sign-clip-production-procedure.md). token rules are in [docs/gloss-schema.md](docs/gloss-schema.md). the runtime model is in [docs/architecture.md](docs/architecture.md).

## how a sign is checked

two validators form the merge gate. they check gloss tokens and lexicon entries:

```bash
python3 scripts/validate_gloss.py data/examples/gloss-demo.json
python3 scripts/lint_lexicon.py
```

| ![number 2](docs/assets/spike-hand-number-2.png) | ![number 3](docs/assets/spike-hand-number-3.png) | ![number 4](docs/assets/spike-hand-number-4.png) |
| --- | --- | --- |
_unambiguous test cases for the pose tables: numbers 2, 3, 4._


a model may propose a draft, but the validators dispose. the review gate in [docs/ai-review.md](docs/ai-review.md) sets the bar: a clip must match its dictionary citation before it is called a sign. never improvise a sign or label a generic gesture as one.

![friend playback index beside its reference](docs/assets/friend-playback-index.webp)
_reviewers compare playback sheets next to reference stills: the friend index._

![five reviewed signs in one strip](docs/assets/fiona-five-strip.webp)
_five reviewed signs in one strip: hello, thank-you, yes, eight, first._



reviewers compare playback sheets next to reference stills. generated images are foils, never references. a human reviewer makes the final call. human eye review is acceptance. per-sign verdicts live in [docs/reviewed-signs.md](docs/reviewed-signs.md), and [docs/inspiration.md](docs/inspiration.md) shows why image generators cannot stand in for the rigs. [docs/reviewer-guide.md](docs/reviewer-guide.md) describes the signer path, and [docs/ai-vs-rig/scorecards.md](docs/ai-vs-rig/scorecards.md) holds the per-gloss pose values.

## repository map

- `assets/` - asset notes; large binaries ship as release files, not in git.
- `data/` - lexicon json, gloss examples, and pose envelopes.
- `docs/` - schema, production procedure, review gates, decisions, and committed host renders.
  host sign motion lives in the [motion gallery](docs/motion-gallery.html);
  its public-safe index is [data/motion-manifest.public.json](data/motion-manifest.public.json):
  16 fiona signs x 3 views (48 entries, 144 files); the live index serves 140 rows.

| ![friend front poster](assets/motion/friend/fiona/front/poster.webp) | ![learn front poster](assets/motion/learn/fiona/front/poster.webp) | ![hello front poster](assets/motion/hello/fiona/front/poster.webp) |
| --- | --- | --- |
_three entries from the motion gallery: friend, learn, hello._

| ![must front poster](assets/motion/must/fiona/front/poster.webp) | ![hi front poster](assets/motion/hi/fiona/front/poster.webp) | ![self front poster](assets/motion/self/fiona/front/poster.webp) |
| --- | --- | --- |
_three more from the gallery: must, hi, self._

| ![load front poster](assets/motion/load/fiona/front/poster.webp) | ![line front poster](assets/motion/line/fiona/front/poster.webp) | ![welcome front poster](assets/motion/welcome/fiona/front/poster.webp) |
| --- | --- | --- |
_and three more: load, line, welcome._

| ![friend moving](assets/motion/friend/fiona/front/motion.gif) | ![learn moving](assets/motion/learn/fiona/front/motion.gif) | ![hello moving](assets/motion/hello/fiona/front/motion.gif) |
| --- | --- | --- |
_the same three signs moving._



| ![thank-you citation card](docs/assets/cards/thank-you.webp) | ![hello citation card](docs/assets/cards/hello.webp) | ![me citation card](docs/assets/cards/me.webp) |
| --- | --- | --- |
_per-sign citation cards: thank-you, hello, me._

| ![self citation card](docs/assets/cards/self.webp) | ![yes citation card](docs/assets/cards/yes.webp) | ![goodbye citation card](docs/assets/cards/goodbye.webp) |
| --- | --- | --- |
_three more cards: self, yes, goodbye._





_counts checked 2026-12-31: 176 lexicon glosses (64 v1 + 112 v2), 22 reviewed fiona clips, 33 reviewed-signs rows, 16 motion signs x 3 views (48 entries, 144 files), live index 140 rows._
- `scripts/` - blender render and export scripts, gloss validators, and qa tools.
- `tests/` - unit tests for the pose metrics.

## built with amazon ergo agents

amazon ergo agents on amazon bedrock fit and repair sign poses in parallel worktrees, and draft and audit these docs. an agent can only finish after the tests, the four-host gate and the bake check pass; a person still reviews the playback. runs, costs and what was slow are in [docs/ergo-agents.md](docs/ergo-agents.md).

| ![rest arms down before](docs/assets/batch9/rest-arms-down-fiona.png) | ![rest arms down after agent repair](docs/assets/batch9/rest-arms-down-exec-fiona.png) |
| --- | --- |
_an ergo agent repair, before and after: rest arms down._

| ![jay before repair](docs/assets/batch9/rest-arms-down-jay.png) | ![jay after agent repair](docs/assets/batch9/rest-arms-down-exec-jay.png) |
| --- | --- |
_a second host, same repair: jay before and after._



earlier drafting and review used meta models; see [docs/meta-models.md](docs/meta-models.md).

## references

signs are authored from American Sign Language Lexicon Video
Dataset (ASLLVD) citation form. the dataset providers ask that
resulting publications and presentations carry these citations:

- Neidle and coauthors 2022, gloss labeling consistency: https://open.bu.edu/handle/2144/45152
- Neidle, Opoku, and Metaxas 2022: https://arxiv.org/abs/2201.07899
- Neidle and Opoku 2021, report 19: https://www.bu.edu/asllrp/rpt19/asllrp19.pdf
- Neidle, Thangali, and Sclaroff 2012: https://open.bu.edu/items/d2222a8c-c015-4a63-8b85-f913546c4358
- Neidle and Vogler 2012: https://www.bu.edu/asllrp/LREC-2012_NV.pdf

Availability note (2026-12-31): open.bu.edu links currently fail certificate verification (certificate expired 2026-12-23, curl exit 60); citations retained, retry after renewal.

experiment inspiration (contrast: GenASL stitches
pose-estimation avatar videos from ASLLVD; this project authors
chereme clips on a rig in Blender and publishes the procedure
per sign):

- https://github.com/aws-samples/genai-asl-avatar-generator
- https://builder.aws.com/content/2iKJEyPEEqXBbJczm14PdU49dSk/generative-ai-powered-american-sign-language-avatars (Alak Eswaradass, Suresh Poopandi, Rob Koch, Jun 27, 2024)

## licensing and credits

code and docs are apache-2.0. rig terms are tracked in the same file. see [docs/asset-licensing.md](docs/asset-licensing.md) for dataset and asset terms and [docs/credits.md](docs/credits.md) for reference attribution. full terms are in [LICENSE](LICENSE).
