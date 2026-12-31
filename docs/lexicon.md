# Lexicon — closed host-dialogue domain

The lexicon is deliberately small: only signs host dialogue
needs, each one AI-reviewed (`docs/ai-review.md`) before use.
Anything outside this list is fingerspelled — never improvised.

ASLLVD dataset citations (required by the data providers in
resulting publications and presentations — full list in
[credits.md](credits.md)): Neidle and coauthors 2022
(https://open.bu.edu/handle/2144/45152); Neidle, Opoku, and
Metaxas 2022 (https://arxiv.org/abs/2201.07899); Neidle and
Opoku 2021, report 19
(https://www.bu.edu/asllrp/rpt19/asllrp19.pdf); Neidle,
Thangali, and Sclaroff 2012
(https://open.bu.edu/items/d2222a8c-c015-4a63-8b85-f913546c4358);
Neidle and Vogler 2012
(https://www.bu.edu/asllrp/LREC-2012_NV.pdf).

Availability note (2026-12-31): open.bu.edu links currently fail certificate verification (certificate expired 2026-12-23, curl exit 60); citations retained, retry after renewal.

Citation sources, per entry (2026-11-04 audit, issue #4 — the
old blanket "authored from ASLLVD citation form" line was wrong).
Three cases: (1) `asllvd_ref` set — citation form is ASLLVD
(14 of 64 entries). (2) Lifeprint page URL in `notes` —
citation form is Lifeprint (27 of 64, including GOODBYE and
PLEASE, both still `proposed` pending chereme spec + clip).
(3) Neither in the entry — then the citation, if any, lives
only in the procedure Reference link that `review_signs.py`
keeps live and code-matched (e.g. SIX via the "6" section's
Lifeprint numbers page). Where no such link exists either —
the factory-authored SORRY, WELCOME, ME, FRIEND and the
remaining `proposed` drafts — the entry is
citation-uncertified until an ai-review round records its
source.

Machine-readable source of truth: `data/lexicon/lexicon.v1.json`
(the `.v1` names the current additive series — see
[gloss-schema.md](gloss-schema.md)).
Schema and entry fields: [ASL Gloss schema](gloss-schema.md).

## Categories (58 signs)

| Category           | Slug             | Signs (gloss)                                                                              | Count |
| ------------------ | ---------------- | ------------------------------------------------------------------------------------------ | ----- |
| Greetings / social | `greetings`      | HELLO, THANK-YOU, GOODBYE, PLEASE, SORRY, WELCOME                                          | 6     |
| Dialogue flow      | `dialogue-flow`  | HELP, FINISH, UNDERSTAND, REPEAT (+AGAIN alias), QUESTION, ANSWER, YOUR-TURN, MY-TURN      | 8     |
| Truth / response   | `truth-response` | YES, NO, RIGHT, WRONG, MAYBE, TRUE, FALSE                                                  | 7     |
| Numbers            | `numbers`        | ONE–NINE, FIRST, SECOND, HOW-MANY                                                          | 12    |
| Reference          | `reference`      | ME, YOU, THIS, WHAT, WHERE, WHO, THAT, HERE                                                | 8     |
| Emotion            | `emotion`        | HAPPY, SAD, FUN                                                                            | 3     |
| Subjects           | `subjects`       | TIME, DAY, PEOPLE, WORK                                                                    | 4     |
| Cloud / AI         | `cloud-ai`       | COMPUTER, LEARN, INTERNET, VIDEO (signs); CLOUD, AWS, DATA, AI, APP, ROBOT (fingerspelled) | 10    |

Final list is the owner's call; this table is a draft. Open
calls: SORRY placement, REPEAT-vs-AGAIN citation form,
YOUR-TURN/MY-TURN construction, FALSE vs F-A-L-S-E, FUN vs FUNNY,
THAT form, HERE vs THIS.

## Rules

1. A sign enters the lexicon as `proposed`. It becomes
   `ai-reviewed` by passing `docs/ai-review.md`, with the
   checklist output recorded in the PR.
2. Only `ai-reviewed` signs may appear in the shipped demo. The ASL Gloss
   service must refuse or fingerspell anything else. The `reviewed`
   mark is reserved for a future signer; entry notes saying
   "reviewer to confirm" are superseded by ADR 0004.
3. Fingerspelling (26 alphabet poses) covers proper nouns and every
   out-of-lexicon word.
4. Regional/dialect variation is noted in the entry when found;
   the build ships one citation form per gloss.
5. Generic host `gesture.glb` clips (wave, heart, big, ...) are body
   language, not American Sign Language (ASL), and are never entered
   in this lexicon.

## Technical vocabulary (v2, proposed)

100 tech-domain signs for cloud/developer host dialogue. Additive v2
per `docs/asl-gloss-core-rules.md` — all entries are `proposed`,
pending AI review. Ships only after passing `docs/ai-review.md`.

Private signs repo holds 129 v2 signs (116 reviewed / 13
proposed); delta 29 with 3 blocked clip-null (AUTO, MESH,
WAY). Port to this fork is open behind issue #2.

Sources:

- CNCF Cloud Native Glossary (https://github.com/cncf/glossary) —
  cloud-native terminology
- Sign Language Tech Interview (https://github.com/signlanguagetech/sign-tech-interview) —
  developer skill domains (JavaScript, TypeScript, React, Angular,
  Node, Flutter, programming paradigms, component lifecycle)

### v2 categories

| Category             | Slug                   | Count |
| -------------------- | ---------------------- | ----- |
| Cloud Native         | `cloud-native`         | 22    |
| Architecture         | `architecture`         | 19    |
| Dev Workflow         | `dev-workflow`         | 21    |
| Tech Verbs           | `tech-verbs`           | 20    |
| Security             | `security`             | 10    |
| Languages/Frameworks | `languages-frameworks` | 8     |

### v2 type breakdown

| Type        | Count |
| ----------- | ----- |
| sign        | 56    |
| fingerspell | 24    |
| compound    | 20    |

Machine-readable source: `data/lexicon/lexicon.v2.json`

## Review workflow

Per clip: author in Blender from ASLLVD reference ->
segmentation visibility quality assurance (QA) (MediaPipe default,
Segment Anything Model 3 (SAM 3) swap) -> AI review
(`docs/ai-review.md`) -> status change in the JSON (one PR per
batch, checklist output in the PR). Signer path, if one ever
joins: [reviewer-guide.md](reviewer-guide.md).
