# status

## 2026-12-31 — public/followups: port-queue link + open.bu.edu availability notes (PR #59 follow-ups)

Fixed the two pre-existing findings noted in PR #59 (out of scope there):

- port-queue link: `docs/reviewed-signs.md` pointed at the old
  `blender-sign-studio-asl-public/issues/2` URL (lowercase, 404 with
  no redirect). Repointed to the live
  `BryanChasko/blender-asl-cheremes-public/issues/2` (200). Only one
  `issues/2` reference existed; old-name release/download URLs still
  resolve 200 via rename redirect, so they were left alone.
- open.bu.edu citations: both `open.bu.edu` links still fail
  certificate verification (certificate expired 2026-12-23, curl exit
  60). Citations kept; added a dated availability note beside each
  citation block (8 files).

Gates: `generate_sign_packages.py --check` CHECK OK (35 packages),
`lint_lexicon.py` PASS (64 entries), `validate_gloss.py --strict`
on `data/examples/gloss-demo.json` GLOSS PASS, `pytest -q tests`
25 passed. `review_signs.py` needs `RIG_DIR` (fails identically on
main; environmental).

## 2026-12-31 — public/assets689: fingerspell handoff + lexicon v2 12-row port + deck cards

Landed (issues #6 media part, #8 lexicon part, #9 cards part):

- `data/lexicon/lexicon.v2.json`: 100 -> 112 signs. The 12 hero
  fingerspell ports (AMAZON SUMERIAN META HOSTS MUSE SPARK WONDER
  GLIMMER IMAGE VOICE TRANSCRIBE SAM) are carried over verbatim
  from the bake repo v2, ai-reviewed with per-row review notes.
- `docs/assets/fingerspell/{amazon,sumerian,meta,hosts}/`: per-word
  webp recording, plain-words manifest, letter stills, and
  close-up finger proofs, copied verbatim from the bake repo
  hero handoff (Blender renders of the Fiona rig).
- `docs/assets/cards/`: 164 deck card stills (256px webp), Blender
  renders of the Fiona rig per `render-card-art.py`.
- Counts stamps refreshed to 176 glosses (64 v1 + 112 v2) in
  `README.md`, `docs/reviewed-signs.md`, and the stamp test.

Gates: `lint_lexicon.py` PASS (64 v1 entries, 0 failures),
`validate_gloss.py` PASS, `pytest -q tests` 18 passed.
`review_signs.py` exits 1 for missing `RIG_DIR` on clean
`origin/main` too, so that failure is environmental, not from
this change (no rig or Blender GPU host in this environment).

Owed / blocked (needs private-lane delivery or a human check):

- #6 set-dressing pixels (11 Muse Image renders + manifest):
  issue text requires confirming image-use terms before public
  reuse; no confirmation on file, so pixels stay out.
- #8 playback-check port (`play_badge_clip.py`): file not present
  in any local lane; needs delivery from the private lane.
- #8 avatar method (`gen-host-avatars.py`): needs a Meta API key
  and a named secret store; not ported.
- #9 avatars (`host-*.webp`) and backdrops (`stage-*.webp`):
  generated-art pixels; the stage generator is not in any local
  lane, so provenance is unclear and terms are unconfirmed.
