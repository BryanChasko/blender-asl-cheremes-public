# ComfyUI container path (pose-conditioned stage visuals)

The stage-visual swap in [architecture.md](architecture.md) is
Stable Diffusion XL (SDXL) Base 1.0 plus canny/depth/union
ControlNets behind ComfyUI, containerized on the ROCm box. This
file records the path, the costs, and the open box-side checks
that [roadmap.md](roadmap.md) points here for. Box-measured
values below are private-lane reports (2026-10-23), not claims
re-verified in this fork.

## Live state

A ComfyUI 0.20.1 service is live on the box (port 8188) with
`sd_xl_base_1.0` plus canny/depth/union-pose ControlNets and 5
LoRAs. Remaining: a clean pose workflow test (the §4 success
ran 512x320 with an unshippable frame — stage-only generation
at the working resolution is still open) plus a metered VRAM
run at that resolution. Prefer using the live service over
rebuilding (Option A).

## 1. Container path

### Option A (recommended): build on the AMD ROCm PyTorch base

The only path with a first-party AMD recipe for ComfyUI on
ROCm: AMD ROCm blog "Running ComfyUI on AMD Instinct"
(`https://rocm.blogs.amd.com/software-tools-optimization/comfyui-on-amd/README.html`).
Its Dockerfile starts `FROM rocm/pytorch-training:v25.2`, clones
ComfyUI plus ComfyUI-Manager and rgthree-comfy nodes, and runs
with `--device=/dev/kfd --device=/dev/dri --group-add=video` on
port 8188.

Caveats, unverified on the box: the AMD recipe targets
Instinct MI300X, not the box's RX 6700 XT (RDNA2/gfx1031,
historically needing `HSA_OVERRIDE_GFX_VERSION=10.3.0`); and
`rocm/pytorch-training` is being deprecated in favor of
`rocm/primus` (ROCm docs "Training a model with Primus and
PyTorch"). Confirm the exact present image tag on the box first
(`docker images | grep -i -E 'rocm|primus|pytorch'`,
`rocminfo | head`).

### Option B (fallback): prebuilt ROCm ComfyUI image

`https://github.com/ai-dock/comfyui` documents
`aidockorg/comfyui-rocm` tags, but Hub showed the newest
(`v0.2.7`/`v0.2.6`/`latest`, checked 2026-10-23) last updated
2024 — smoke test only, not the production path.

## 2. Checkpoints and licenses (sizes verified via HF API + HTTP headers, 2026-10-23)

| Item | Value |
| ---- | ----- |
| SDXL Base 1.0 (`stabilityai/stable-diffusion-xl-base-1.0`, `sd_xl_base_1.0.safetensors`) | 6,938,078,334 B (~6.94 GB); license `openrail++` (commercial use restricted — see `asset-licensing.md`) |
| ControlNet canny fp16 (`diffusers/controlnet-canny-sdxl-1.0`) | 2,502,139,136 B (~2.50 GB); license `openrail++` |
| ControlNet depth fp16 (`diffusers/controlnet-depth-sdxl-1.0`) | 2,502,139,134 B (~2.50 GB) |
| Control-LoRA pose: sibling file `control-lora-openposeXL2-rank256.safetensors` inside `thibaud/controlnet-openpose-sdxl-1.0` (not the `stabilityai/control-lora` artifact) | 774,423,024 B (~0.77 GB); HF API sibling listing re-verified 2026-12-26; license `other` — re-check before shipping |

Start with ONE fp16 ControlNet (canny OR depth), never the fp32
variant (5.0 GB weights OOM a 12 GB card). The 0.77 GB
Control-LoRA is the lightweight pose path.

## 3. Fit math for 12 GB (arithmetic, not measured on-box)

Worst-case peak at 1024x1024 with a full fp16 ControlNet lands
marginal (~11–13 GB): fits only with text-encoder offload plus
VAE tiling/slicing, or it OOMs. What makes it comfortable: work
at 768x512 (activations ~2.7x smaller than 1024x1024), use the
0.77 GB Control-LoRA instead of the 2.5 GB ControlNet (peak
~8–9 GB), keep batch size 1 and `--fp16-vae
--use-split-cross-attention`, and append `--lowvram` only if
1024 still OOMs. Disk: ~33–42 GB total against 153 GB free
(reported 2026-10-23).

## 4. Metered runs (reported 2026-10-23, live :8188 service)

- Attempt 1 — SDXL fp16 + canny fp16, 768x512, 20 steps:
  INTERRUPTED at KSampler after ~9.7 min, VRAM pinned at
  12.3/12.9 GB. Do not run this config again.
- Attempt 2 — DreamShaperXL Turbo + canny fp16, 512x320,
  8 steps, cfg 2.0: SUCCESS in ~2.4 min, pose following
  confirmed end to end (canny of host still holds the pose).
- Art-direction caveat: the test output rendered the posed
  figure as an unclothed mannequin — the "empty stage" brief
  does not survive pose conditioning by prompt alone. Never
  ship that frame (deleted, not committed). Next iteration:
  mask the figure region and generate stage only, or add
  clothed-figure negatives and keep strength low.

## 5. Verification checklist (all open — do on the box)

- [ ] `rocm-smi`, `rocminfo | grep gfx`, `df -h`, `docker images` output saved.
- [ ] Container boots, `http://<ip>:8188` serves ComfyUI.
- [ ] SDXL base loads; 768x512 txt2img completes; `rocm-smi` peak noted.
- [ ] ControlNet/Control-LoRA conditions a signing-torso pose; 1024 peak noted; `--lowvram` need recorded.
- [ ] HF license review for the chosen ControlNet weights recorded in `docs/asset-licensing.md`.
