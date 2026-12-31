# SAM segmentation on the factory EC2 GPU (issue #3)

Supersedes the hosted-API framing in the earlier blocked note on issue #3.
Segmentation runs open weights on the factory's own EC2 GPU instance via
SSM. No hosted inference service, no API keys, no network in the inference
path: weights are downloaded once at deployment time into a local snapshot
dir and loaded with `local_files_only`.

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
`scripts/qa/sam-ec2.Dockerfile`: base above + `python3-pip` +
`torch==2.4.1` (cu124 wheel index) + `transformers==4.46.3`,
`huggingface-hub==0.26.2`, `numpy==1.26.4`, `pillow==10.4.0`,
`einops==0.8.0`.

## Weights (open, ungated)

| model | snapshot repo + revision | artifact | URL | license |
| --- | --- | --- | --- | --- |
| SAM 2.1 hiera-large | `facebook/sam2.1-hiera-large@665f8e2ad61cf5f53d65644ff27c8ee525124610` | `model.safetensors` | https://huggingface.co/facebook/sam2.1-hiera-large/resolve/665f8e2ad61cf5f53d65644ff27c8ee525124610/model.safetensors | Apache-2.0 |
| GroundingDINO base | `IDEA-Research/grounding-dino-base@12bdfa3120f3e7ec7b434d90674b3396eccf88eb` | `model.safetensors` | https://huggingface.co/IDEA-Research/grounding-dino-base/resolve/12bdfa3120f3e7ec7b434d90674b3396eccf88eb/model.safetensors | Apache-2.0 |

Generation choice: SAM 3 weights are gated (unauthenticated HEAD returned
HTTP 401 at probe time), so the latest generation with ungated weights,
SAM 2.1, is deployed. SAM 2.1 is promptable by region rather than by text,
so phrase-to-region grounding uses local GroundingDINO snapshots and SAM
2.1 produces the masks. Both snapshots report `gated: false` and
`license: apache-2.0` via the model API at deploy time. SAM 2.1 snapshot
files fetched: `*.json`, `*.safetensors`, `*.yaml` (the `.pt` alternate is
not needed by the transformers loader). GroundingDINO files fetched:
`*.json`, `*.safetensors`, `*.txt`.

Local weight dirs on the instance: `/root/sam-weights/sam2.1-hiera-large`,
`/root/sam-weights/grounding-dino-base`.

## Harness

`scripts/qa/sam_ec2_segment.py` loads both snapshots with
`local_files_only=True` (hub forced offline), detects regions per phrase
(`hands` -> query `hand`, `person` -> query `person`), segments each
region with SAM 2.1 (best of multimask by IoU score), unions masks per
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
bash scripts/qa/ec2/asl-ec2.sh run sam-build1 <public-worktree> '<docker build + snapshot_download weights>'
```

Inference (the five `docs/ai-vs-rig` rig stills; stills ship in the SSM
overlay via `ASL_EC2_EXTRA`):

```
COPYFILE_DISABLE=1 ASL_EC2_PROFILE=jitsi-video-hosting ASL_IID=i-06df17bb158b552e0 \
ASL_EC2_EXTRA="docs/assets/spike-sign-thank-you.png docs/assets/spike-sign-hello.png docs/assets/spike-sign-yes.png docs/assets/spike-sign-eight.png docs/assets/spike-sign-first.png" \
bash scripts/qa/ec2/asl-ec2.sh run sam-run1 <public-worktree> \
'docker run --rm --gpus all -v $PWD:/work/repo:ro -v $OUT:/out -v /root/sam-weights:/weights:ro sam-seg:cu124-torch241 python3 /work/repo/scripts/qa/sam_ec2_segment.py --sam-dir /weights/sam2.1-hiera-large --gdino-dir /weights/grounding-dino-base --device cuda --out-dir /out/sam docs/assets/spike-sign-thank-you.png docs/assets/spike-sign-hello.png docs/assets/spike-sign-yes.png docs/assets/spike-sign-eight.png docs/assets/spike-sign-first.png' \
--timeout 1200
```

## Results

Status at 2026-12-31T16:50Z: deployment partial, mask results pending.
Completed before the SSM agent loss: instance verification, Docker +
NVIDIA Container Toolkit install, pinned base image pull (digest above).
The image build SSM command (`sam-build1`) hit the 1800s SSM execution
cap (local exit 124, agent-side Cancelled), and the SSM agent has shown
`ConnectionLost` with last ping `2026-12-31T16:18:28Z` since then
(`describe-instance-information`); new SSM commands return Failed with
empty output while EC2 instance status stays `running` / `ok`. No mask
stats exist yet, so no results table is claimed here.

Resume steps once the agent is back (owner-side guest action; instance
lifecycle changes are outside the deployment lane):

1. `systemctl restart amazon-ssm-agent` on the guest (or owner reboot).
2. Rerun the `sam-build1` and inference commands above; the Docker layer
   cache and `/root/sam-weights` persist on the root volume, so completed
   layers and any finished snapshot files are reused.
3. Fill the per-image mask table (hands/person pixels + containment for
   the five rig stills) from `results.json` in the run output dir.
