# rest-arms-down GPU execution proof (issue #2)

Public-fork follow-up to #57 (ported `export_rest_clip.py` +
`verify_sign_clip_bake.py` without Blender execution). This branch
runs both and records the proof. Closes #2.

## Host and guards (all verified before any Blender run)

- Machine `i-06df17bb158b552e0` (`blender-asl-cheremes`):
  tag `lease-until=2027-01-01T05:00:00Z` confirmed via
  `describe-tags`; SSM `PingStatus: Online`
  (Agent 3.3.5828.0, Amazon Linux 2023).
- Echo probe `AWS-RunShellScript echo SSM_PROBE_OK ...` returned
  `Status: Success`, `StandardOutputContent: SSM_PROBE_OK 2026-12-31T21:57:27Z`.
- No reboot, no package/driver changes, no start/stop/tag calls.
  GPU checkout is an isolated clone at `/tmp/restexec`
  (origin/main `ffe50c9`); the `~/signs` bake checkout untouched.

## Runs (Blender 5.2.5 LTS, NVIDIA A10G, driver 620.70.10)

`RIG_DIR=/root/work/repo/fixtures/hosts` in all runs.
`--idle-from` is the same idle clip for export and verify, per host.

Export:

```sh
blender -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/export_rest_clip.py -- \
  --host fiona --out /tmp/restexec-out/rest-arms-down-fiona.glb \
  --idle-from /root/work/repo/fixtures/animations/adult_female/stand_idle.glb
# CLIP_OK /tmp/restexec-out/rest-arms-down-fiona.glb action=rest-arms-down

blender -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/export_rest_clip.py -- \
  --host jay --out /tmp/restexec-out/rest-arms-down-jay.glb \
  --idle-from /root/work/repo/fixtures/animations/adult_male/stand_idle.glb
# IDLE_OK 37 bones ... CLIP_OK /tmp/restexec-out/rest-arms-down-jay.glb action=rest-arms-down
```

Verify (`ANIM_DIR` set because `--clip`'s default evaluates
`_default_anim_dir()` eagerly even when `--clip` is passed):

```sh
ANIM_DIR=/root/work/repo/fixtures/animations/adult_female blender ... \
  -P scripts/qa/verify_sign_clip_bake.py -- \
  --clip /tmp/restexec-out/rest-arms-down-fiona.glb \
  --sign rest-arms-down --host fiona \
  --idle-from /root/work/repo/fixtures/animations/adult_female/stand_idle.glb
# BAKE_OK worst=0.0000 rad (tol 0.020), 28/28 OK, 0 MISS

ANIM_DIR=/root/work/repo/fixtures/animations/adult_male blender ... \
  -P scripts/qa/verify_sign_clip_bake.py -- \
  --clip /tmp/restexec-out/rest-arms-down-jay.glb \
  --sign rest-arms-down --host jay \
  --idle-from /root/work/repo/fixtures/animations/adult_male/stand_idle.glb
# BAKE_OK worst=0.0000 rad (tol 0.020), 28/28 OK, 0 MISS
```

Full logs: [restexec-bake.log](restexec-bake.log).

## Eye-check (baked clip retargeted onto the rig, frame 36, full-body framing)

- `rest-arms-down-exec-fiona.png`: arms hang at the sides, relaxed
  hands, upright stance — rest, no T-pose. PASS.
- `rest-arms-down-exec-jay.png`: male host, arms at the sides,
  relaxed — rest, no T-pose. PASS.
- Correction recorded: the first jay still silently rendered the
  fiona rig (the still helper defaulted `HOST_NAME` to fiona and
  never parsed `--host`; byte size coincidentally matched).
  Caught by eye-check, helper fixed to parse `--host`, jay still
  re-rendered on the jay rig (`STILL_HOST jay`, new md5). The
  committed jay still is the corrected one.
