# SAM segmentation on the factory EC2 GPU (issue #3)

Supersedes the hosted-API framing in the earlier blocked note on issue #3.
Segmentation runs open weights on the factory's own EC2 GPU instance via
SSM. No hosted inference service, no API keys, no network in the inference
path: weights are downloaded once at deployment time into local dirs
(GroundingDINO snapshot loaded with `local_files_only`; SAM 2.1 loaded
from a local checkpoint file).

## Instance

- Instance: `i-06df17bb158b552e0`, `g5.xlarge`, account `170473530355`,
  region `us-west-2`, profile `jitsi-video-hosting`.
- Project tag: `Project=blender-asl-cheremes` (verified by
  `describe-instances` at deploy time; lease tag `lease-until` present).
  The other running GPU in the account at probe time
  (`i-03e94b35e95d45918`, `g6.xlarge`, `Project=nfl-factory`) belongs to a
  different project and was not touched. No instance was started, stopped,
  or retagged by this deployment.
- `nvidia-smi` header at probe time:

```
| NVIDIA-SMI 620.70.10              KMD Version: 620.70.10     CUDA UMD Version: 13.5     |
|   0  NVIDIA A10G                    On  |   00000000:00:1E.0 Off |                    0 |
|  0%   19C    P8             17W /  300W |     162MiB /  23028MiB |      0%      Default |
```

Host: Amazon Linux 2023, 200G root volume, 15G RAM. Docker was absent and
was installed at deploy time (`docker` 25.0.14 from the AL2023 repo, plus
NVIDIA Container Toolkit 1.20.3, `nvidia-ctk runtime configure
--runtime=docker`).

## Container

Pinned base image (digest recorded from `docker images --digests` on the
instance after pull):

- `nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04@sha256:2fcc4280646484290cc50dce5e65f388dd04352b07cbe89a635703bd1f9aedb6`

Derived image `sam-seg:cu124-torch241` is built from
`scripts/qa/sam-ec2.Dockerfile`: base above + `python3-pip`, `git` +
`torch==2.4.1` (cu124 wheel index, own layer) + `transformers==4.52.4`,
`huggingface-hub==0.30.0`, `numpy==1.26.4`, `pillow==10.4.0`,
`einops==0.8.0` (GroundingDINO via transformers) + canonical SAM 2 code
from `facebookresearch/sam2@2b90b9f5ceec907a1c18123530e92e794ad901a4`
(image predictor). transformers exports no `Sam2Model` in 4.46.3,
4.49.0, or 4.52.4 (verified by container imports on the instance), so
SAM 2.1 runs via the canonical package + original checkpoint.
Observed build on the instance (pre-sam2 layer):
`sha256:c8538c0195a8a31660ccf27667afb8d68d1d0d93edcfe268be86ac8e8fe30551`.
The final rebuild including the sam2 layer was launched detached;
completion was not observed (instance stopped, see Results).

## Weights (open, ungated)

| model | snapshot repo + revision | artifact | URL | license |
| --- | --- | --- | --- | --- |
| SAM 2.1 hiera-large | `facebook/sam2.1-hiera-large@665f8e2ad61cf5f53d65644ff27c8ee525124610` | `sam2.1_hiera_large.pt` (898083611 bytes) | https://huggingface.co/facebook/sam2.1-hiera-large/resolve/665f8e2ad61cf5f53d65644ff27c8ee525124610/sam2.1_hiera_large.pt | Apache-2.0 |
| GroundingDINO base | `IDEA-Research/grounding-dino-base@12bdfa3120f3e7ec7b434d90674b3396eccf88eb` | `model.safetensors` | https://huggingface.co/IDEA-Research/grounding-dino-base/resolve/12bdfa3120f3e7ec7b434d90674b3396eccf88eb/model.safetensors | Apache-2.0 |

Generation choice: SAM 3 weights are gated (unauthenticated HEAD returned
HTTP 401 at probe time), so the latest generation with ungated weights,
SAM 2.1, is deployed. SAM 2.1 is promptable by region rather than by text,
so phrase-to-region grounding uses local GroundingDINO snapshots and SAM
2.1 produces the masks. Both repos report `gated: false` and
`license: apache-2.0` via the model API at deploy time. SAM 2.1 files on
the instance: `sam2.1_hiera_large.pt` + `sam2.1_hiera_l.yaml` (a
safetensors snapshot was also fetched in the first attempt; the final
harness uses the `.pt` checkpoint). GroundingDINO files fetched:
`config.json`, `model.safetensors` (933400872 bytes),
`preprocessor_config.json`, `special_tokens_map.json`, `tokenizer.json`,
`tokenizer_config.json`, `vocab.txt`.

Local weight dirs on the instance: `/root/sam-weights/sam2.1-hiera-large`,
`/root/sam-weights/grounding-dino-base`.

## Harness

`scripts/qa/sam_ec2_segment.py` loads GroundingDINO from a local
snapshot (`local_files_only=True`, hub forced offline) and SAM 2.1 from
a local checkpoint via the canonical predictor (`build_sam2` with
`configs/sam2.1/sam2.1_hiera_l.yaml`, `SAM2ImagePredictor.predict` per
region, best multimask by score). It detects regions per phrase
(`hands` -> query `hand`, `person` -> query `person`) and unions masks per
phrase, writes `<slug>-hands.png`, `<slug>-person.png`,
`<slug>-overlay.png`, and `results.json` with per-phrase pixel counts,
fractions, extents, region scores, and containment:

- `hands_in_person = |hands ∩ person| / |hands|`
- `person_in_hands = |person ∩ hands| / |person|`

## Run command

Deployment (SSM, from the signs repo checkout so `asl-ec2.sh` is the
`scripts/qa/ec2/asl-ec2.sh` on that path):

```
COPYFILE_DISABLE=1 ASL_EC2_PROFILE=jitsi-video-hosting ASL_IID=i-06df17bb158b552e0 \
bash scripts/qa/ec2/asl-ec2.sh refresh-base
COPYFILE_DISABLE=1 ASL_EC2_PROFILE=jitsi-video-hosting ASL_IID=i-06df17bb158b552e0 \
bash scripts/qa/ec2/asl-ec2.sh run sam-docker1 <public-worktree> '<install docker + toolkit, pull pinned base>'
COPYFILE_DISABLE=1 ASL_EC2_PROFILE=jitsi-video-hosting ASL_IID=i-06df17bb158b552e0 \
bash scripts/qa/ec2/asl-ec2.sh run sam-build1 <public-worktree> '<docker build, detached: nohup docker build -f scripts/qa/sam-ec2.Dockerfile -t sam-seg:cu124-torch241 . > /tmp/sam-build.log 2>&1 &>'
```

Long foreground SSM shells coincided repeatedly with agent loss and
instance lifecycle churn (see Results), so builds and inference run
detached on the guest and are polled with short SSM runs
(`tail /tmp/sam-build.log`, `docker images sam-seg`).

Inference (the five `docs/ai-vs-rig` rig stills; stills ship in the SSM
overlay via `ASL_EC2_EXTRA`):

```
COPYFILE_DISABLE=1 ASL_EC2_PROFILE=jitsi-video-hosting ASL_IID=i-06df17bb158b552e0 \
ASL_EC2_EXTRA="docs/assets/spike-sign-thank-you.png docs/assets/spike-sign-hello.png docs/assets/spike-sign-yes.png docs/assets/spike-sign-eight.png docs/assets/spike-sign-first.png" \
bash scripts/qa/ec2/asl-ec2.sh run sam-run1 <public-worktree> \
'nohup docker run --rm --gpus all -w /work/repo -v $PWD:/work/repo:ro -v $OUT:/out -v /root/sam-weights:/weights:ro sam-seg:cu124-torch241 python3 /work/repo/scripts/qa/sam_ec2_segment.py --sam-checkpoint /weights/sam2.1-hiera-large/sam2.1_hiera_large.pt --gdino-dir /weights/grounding-dino-base --device cuda --out-dir /out/sam docs/assets/spike-sign-thank-you.png docs/assets/spike-sign-hello.png docs/assets/spike-sign-yes.png docs/assets/spike-sign-eight.png docs/assets/spike-sign-first.png > /tmp/sam-infer.log 2>&1 & echo infer_pid=$!' \
--timeout 300
```

Poll with short SSM runs (`tail /tmp/sam-infer.log`; copy
`/root/w/<tag>/out/sam/*` into the polling run `$OUT/sam` so the
standard out-sync carries masks + `results.json` back).
```

## Results

Status at 2026-12-31T18:41Z: BLOCKED, no mask stats claimed. Single
missing piece: a running instance with a live SSM agent. Instance
lifecycle actions are outside this lane, so the instance was not
started by this deployment.

Timeline (UTC, 2026-12-31):

- 16:13Z probe OK: A10G header above; SAM 2.1 HEAD HTTP 302
  (ungated), SAM 3 HEAD HTTP 401 (gated); Docker absent.
- 16:17Z Docker 25.0.14 + toolkit 1.20.3 installed; base image pulled
  (digest above); container CUDA 12.4.1 banner OK.
- 16:18:28Z last SSM agent ping before first loss (`ConnectionLost`);
  `sam-build1` TimedOut at 1800s (exit 124). The detached guest-side
  build nevertheless completed (image present at next check).
- 16:50:40Z agent Online again. Weights downloaded in 38s
  (`892M` GroundingDINO dir incl. 933400872-byte safetensors; SAM dir
  incl. 898083611-byte `.pt` fetched 17:29Z); container GPU check
  printed `2.4.1+cu124 4.46.3 True`.
- 17:12Z foreground inference TimedOut at 1200s with empty output;
  detached rerun log (17:22Z, agent back after ~32 min) showed
  `ImportError: cannot import name 'Sam2Model'`. Pins 4.49.0 and
  4.52.4 verified to lack the export on-instance; harness switched to
  the canonical sam2 package + `.pt` checkpoint (missing `git` in
  image fixed in the Dockerfile).
- 17:40Z `sam-build7` SSM TimedOut at 600s (exit 124); detached build
  outcome unobserved.
- 18:41:49Z instance `State` is `stopped` (owner/sweeper lifecycle, not
  this lane); SSM instance list empty. Lease tag still reads
  `2026-12-31T20:03:00Z`.

Resume steps (owner starts the instance via the owning lane; the root
volume persists, so Docker images/cache and `/root/sam-weights`
survive):

1. Start `i-06df17bb158b552e0`; confirm SSM agent Online.
2. Short SSM runs only: check `/tmp/sam-build7.log` + `docker images
   sam-seg`; rebuild detached if the sam2 layer is missing.
3. Detached inference per the run command above; poll the guest log.
4. Fill the per-image mask table (hands/person pixels + containment
   for the five rig stills) from `results.json`, then PR + triple
   review (lite -> pro -> ergo, stop at first FAIL).
