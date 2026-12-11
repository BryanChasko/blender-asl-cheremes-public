# Asset pipeline — Meta Image + SAM via Model API

Live-site rule: this repo never edits the site. It produces
assets and procedures the site team pulls in.

## Host icons: provenance gap

The live page's host icons (fiona, cristine, maya, jay,
grace, luke, preston, wes) were built by the site team with
Muse Image edits over live refs. That pipeline is NOT
documented here — no prompts, no seeds, no style spec. Do
not claim otherwise. The icon below proves the public repo
can replicate the style from scratch; the backlog issues
track the rest.

## Replicated: category icon (proof)

Note (2026-12-11 public hygiene): the generated icon/backdrop/caption files named in this doc (`docs/assets/icon-*.webp`, `docs/assets/backdrop-*.webp`, `docs/assets/caption-skin.webp`) are ai_non_host and were removed from the public repo. this doc stays as a pipeline record; host rig stills were kept.

`docs/assets/icon-say-hi.webp` — generated 2026-11-06, one
call, first attempt, 105 KB webp:

```
POST https://api.meta.ai/v1/images/generations
Authorization: Bearer $MODEL_API_KEY  # providers.meta.api_key in ~/.config/muse/auth.json
Content-Type: application/json
{"model": "muse-image-1.0",
 "prompt": "flat vector app icon, waving hand, teal background, gold ring border, minimal, no text, kid-friendly signing game UI asset"}
```

Usage: 17838 in / 1622 out. Verdict: on-style (teal, gold
ring, no text). The style lever is adjectives, not pose
control — there is no pose conditioning on this endpoint;
`/v1/images/edits` carries reference images when a pose
must survive.

## Backlog for the site team

- Category icons: DONE 2026-11-06, all seven in
  `docs/assets/icon-*.webp` (say-hi, numbers,
  people-places, spell-it, make-build, quiz, practice).
  Eyeballed: all on-style. One note: make-build drifts
  off-palette (pale-blue wrench, orange block) — one
  regen with "teal and gold only" if the team wants it
  strict. Per-call usage ~10–29k tokens; total under
  150k for the set.
- Caption window skin: DONE 2026-11-06,
  `docs/assets/caption-skin.webp` — dark glass, gold
  border, tail down-left, empty center, no text. Slice
  in CSS.
- Camera/footer treatments: DONE 2026-11-06 — five
  views, all rig-rendered: full-body (`full-body`),
  signing (`signing-torso`), face (`face-neutral`), torso
  (`docs/assets/cam-torso.png` via new `cam-torso`),
  hands (`docs/assets/cam-hands.png` via new `cam-hands`,
  clasp close-up reads at card size).
- Sprites + webp loops: DONE 2026-11-06, two proofs:
  `docs/assets/sign-goodbye-move.webp` and
  `docs/assets/sign-help-move.webp` (two-hand draft lifts
  cleanly). 48 rendered frames collapse to 25 distinct
  (12 rest-hold + 13 end-hold are byte-identical;
  encoders dedupe exact duplicates). Motion fully
  covered: 23-frame arc intact. `--shot sign-<gloss>-move`
  now resolves for every gloss (auto-registry in
  render_host_shots.py).
- Shader-layer art: DONE 2026-11-06, three empty-stage
  backdrops in `docs/assets/backdrop-*.webp` (lagoon dusk,
  night jungle with gold moon + fireflies, dawn savanna).
  All eyeballed: no characters, no text, host stands center.
  Dawn skews gold by design; night is the closest palette
  match. These are flat plates, not 3D scenes — the site
  team composites hosts over them.

## SAM joint labeling: scope and status

SAM 3.1 segments named regions (boxes + masks), not
skeleton keypoints. It cannot return joint angles. Its QA
use is region verification: segment "hand" + "face" on a
citation still, then check containment/overlap numbers
against the claim (e.g. chin contact = hand mask touching
face mask). Procedure:

```
POST https://api.meta.ai/v1/responses
{"model": "sam-3.1", "stream": false,
 "input": [{"type": "message", "role": "user", "content": [
   {"type": "input_text", "text": "signing hand"},
   {"type": "input_image",
    "image_url": "<raw.githubusercontent URL of the still>"}]}]}
```

Shape rules from the SAM docs: wrap content in a
`message` object, one noun phrase per request (run "face"
separately), stream for video. Parse with
`@meta-sam/parser` (`parseImageStream`,
`decodeMaskToRaster`) — never hand-parse the grammar.

Status 2026-11-06: `rate_limit_exceeded` on seven
attempts, including the corrected shape (message wrapper,
single concept) over both streaming and non-streaming
paths — while image generation on the same key succeeds.
Verdict: the wall is endpoint-side (sam-3.1 capacity or
provisioning on this account), not the request. Verdicts
stay author-inspected until a call succeeds. Wave spend to
date: 7 images, 2 transcripts, 0 SAM masks. No hand-check
claim is made from SAM.
