# ergo agents on amazon bedrock

## what ergo does here

amazon ergo builds and repairs asl sign clips for this project. the model is
amazon ergo, bedrock model id us.amazon.ergo-1.0 in us-west-2, called through
the bedrock runtime converse api with tool use. the harness is
ergo_lab/agent.py, and both it and the sign worktrees live in private repos.
this public repo shows docs and a playback contact sheet, not the harness
code. one python process reads a manifest of tasks (jsonl). --workers n runs
n agents in parallel threads, each in its own git worktree of the signs repo.
a lead agent (kiro) writes briefs and manifests, merges worktrees, reruns
gates, and builds the site. a shared token and cost budget stops the fleet
when crossed. (harness facts)

## the agent loop and its tools

each turn the model reads state, calls tools, and checks the results. the
loop repeats until finish accepts or the budget stops the run.

| group     | tools                                         | use                                                                                                                                |
| --------- | --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| read      | list_files, read_file, search_text            | inspect the worktree                                                                                                               |
| write     | write_file, edit_file                         | change source files                                                                                                                |
| sign data | merge_reference_map, add_sign_row, set_layout | update reference and layout data                                                                                                   |
| fit       | run_fit, apply_fit                            | run the ik or fit_pose solver for side r or l, then apply the result                                                               |
| measure   | measure_two_hand                              | measure wrist distance, index-tip distance, and left-right asymmetry against the reference in shoulder widths; not a contact score |
| verify    | run_tests, run_checks, run_gate               | run tests, checks, and the four-host blender gate                                                                                  |
| export    | export_clip, verify_clip                      | export the clip and verify the bake                                                                                                |
| finish    | finish                                        | claim done, only after the gate passes                                                                                             |

## the finish gate

an agent cannot claim done. finish refuses until tests, checks, the
four-host gate, export, and bake verification pass on the final source,
plus the two-hand metric for two-handed signs. the lead agent merges
worktrees and runs the gates again before the site build. a done status
always has evidence behind it. (harness facts)

## parallel fleets

run r5 ran 5 signs at once: goodbye, no, thank-you, and yes finished,
question blocked. run r4 ran 2: friend finished, hello blocked. the r4 friend
done was not clean: its left arm copied the right arm. eye review later found
the mirror, and the r11 to r15 runs tried to repair it. model turns run in
parallel, but every blender call queues on one gpu lock. (harness facts)

the table below comes from the runs summary. run names are shortened from
ergo-agent-20261204-*. tasks in run is the number of agents in that run.

| run          | tasks in run | task      | status  | turns | cost usd |
| ------------ | ------------ | --------- | ------- | ----- | -------- |
| r10-question | 1            | question  | done    | 8     | 0.0195   |
| r11-friend   | 1            | friend    | blocked | 24    | 0.1318   |
| r14-friend   | 1            | friend    | blocked | 14    | 0.0380   |
| r15-friend   | 1            | friend    | blocked | 20    | 0.1400   |
| r4           | 2            | friend    | done    | 16    | 0.0336   |
| r4           | 2            | hello     | blocked | 20    | 0.1737   |
| r5           | 5            | goodbye   | done    | 9     | 0.0221   |
| r5           | 5            | no        | done    | 9     | 0.0245   |
| r5           | 5            | question  | blocked | 20    | 0.1047   |
| r5           | 5            | thank-you | done    | 17    | 0.0925   |
| r5           | 5            | yes       | done    | 9     | 0.0242   |
| r6-hello     | 1            | hello     | done    | 7     | 0.0215   |
| r8-question  | 1            | question  | blocked | 14    | 0.0757   |

## totals

the runs summary counts 8 runs, 13 tasks, 187 turns, and 0.9018 usd:
7 done, 6 blocked. it covers only runs that wrote report.json. runs r2,
r3, r7, r9, r12, and r13 have no report.json and are not counted, so the
totals are a floor, not the full spend. (runs summary, harness facts)

## what was slow and why

the friend left-arm repair ran serially from r11 to r15, one agent per run.
the slow part was the serial loop: one agent, one four-host fit per turn,
about 19 minutes per fit_pose_left call. the gpu lock was not the cause for a
single agent. blender runs on one shared spot g6.4xlarge instance, and a file
lock serializes gpu calls, but that matters only when several agents queue.
the serial repair also spent turns on blocked runs without reaching done.
(harness facts, runs summary)

## what changes next

- batch candidates in one blender pass instead of one fit per call.
- fan out agents on independent parts of a sign, not on serial retries of
  the same part.
- use docs mode, added 2026-12-04. it runs ergo agents on text tasks with
  writes limited to named files. this doc, the readme audits, and the asset
  provenance audit were written by ergo agents in docs mode, run as parallel
  fleets: 3 agents, then 2, then 3. (harness facts)

## docs fleet: one big task versus shards

the readme and asset audits for this repo ran as docs fleets (2026-12-04).
costs are estimates from token counts in the harness reports.

| run     | agents | task             | status                      | turns | cost usd |
| ------- | ------ | ---------------- | --------------------------- | ----- | -------- |
| docs-r1 | 3      | readme-audit     | blocked, fleet token budget | -     | -        |
| docs-r1 | 3      | asset-audit      | blocked, fleet token budget | -     | -        |
| docs-r1 | 3      | ergo-doc         | done                        | 4     | 0.0461   |
| docs-r2 | 2      | asset-audit      | done                        | 17    | 0.3982   |
| docs-r2 | 2      | readme-audit     | blocked                     | 24    | 0.3132   |
| docs-r3 | 3      | readme-shard1    | done                        | 5     | 0.0726   |
| docs-r3 | 3      | readme-shard2    | done                        | 5     | 0.0982   |
| docs-r3 | 3      | readme-shard3    | done                        | 5     | 0.0761   |
| docs-r4 | 1      | ergo-doc-fix     | done                        | 5     | 0.0387   |
| docs-r5 | 2      | readme-draft     | done                        | 8     | 0.1335   |
| docs-r5 | 2      | ref-still-unlink | blocked                     | 12    | 0.1801   |

total 1.3567 usd. one agent auditing the whole 658-line readme read for 24
turns and wrote nothing. three agents, one per 220-line range, each finished
in 5 turns, and one more agent merged their tables into the draft in 8. the
r1 budget stop came from cache reads: every turn resends the context, so a
long exploring agent spends tokens fast. ref-still-unlink hit its turn cap
after removing every reference; the lead checked the result with git grep.

## what ergo does not do

ergo never judges images. it does not look at playback sheets and call a
sign correct. acceptance is a human eye review of playback sheets next to
the reference stills. the lead agent does not author poses, with one
exception: the friend twist cap, after the owner saw the wrist wrung on fiona
at frame 66. the end wrist was set halfway between start and end orientation,
88 degrees from start instead of 176. it is logged as manual work, not ergo
work. agents produce candidates and evidence; people decide. (harness facts)
