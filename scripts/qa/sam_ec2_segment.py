#!/usr/bin/env python3
"""Segment local rig stills with local weights: text regions + SAM 2.1 masks.

Phrases handled: ``hands`` and ``person``. GroundingDINO (local snapshot)
turns each phrase into image regions; SAM 2.1 (local checkpoint) turns each
region into a mask. Per phrase the masks are unioned. The report carries
per-phrase pixel counts and numeric containment (hands inside person, and
person inside hands).

No network in the inference path: weights load with ``local_files_only``
and the hub is forced offline before transformers imports. Weights are
fetched once during deployment (see docs/sam-ec2.md), never here.

Usage (inside the pinned container, weights mounted read-only):
  python3 scripts/qa/sam_ec2_segment.py \
    --sam-checkpoint /weights/sam2.1-hiera-large/sam2.1_hiera_large.pt \
    --gdino-dir /weights/grounding-dino-base \
    --out-dir $OUT/sam \
    docs/assets/spike-sign-thank-you.png docs/assets/spike-sign-hello.png
"""

import argparse
import json
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

# Phrase -> detector query. GroundingDINO is queried per phrase so scores
# stay attributable per phrase.
PHRASE_QUERIES = {"hands": "hand", "person": "person"}
DEFAULT_PHRASES = ("hands", "person")


def containment(part, whole):
    """Fraction of ``part`` pixels that lie inside ``whole``; None if empty."""
    part_px = int(part.sum())
    if part_px == 0:
        return None
    return round(float((part & whole).sum()) / part_px, 6)


def mask_stats(mask):
    """Pixel count, fraction, and [x0, y0, x1, y1] extent of a bool mask."""
    import numpy as np

    h, w = mask.shape
    px = int(mask.sum())
    stats = {"pixels": px, "fraction": round(px / float(h * w), 6) if h * w else 0.0}
    if px:
        ys, xs = np.nonzero(mask)
        stats["extent"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    else:
        stats["extent"] = None
    return stats


def load_models(sam_checkpoint, sam_config, gdino_dir, device):
    """Load GroundingDINO (local snapshot) + SAM 2.1 (local checkpoint)."""
    import torch
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor
    from transformers import (
        AutoProcessor,
        GroundingDinoForObjectDetection,
    )

    torch.manual_seed(0)
    gdino_proc = AutoProcessor.from_pretrained(gdino_dir, local_files_only=True)
    gdino = GroundingDinoForObjectDetection.from_pretrained(
        gdino_dir, local_files_only=True
    ).to(device)
    gdino.eval()
    model = build_sam2(sam_config, sam_checkpoint, device=device)
    sam_predictor = SAM2ImagePredictor(model)
    return gdino_proc, gdino, sam_predictor


def detect_regions(gdino_proc, gdino, image, query, device, region_threshold, text_threshold):
    """GroundingDINO regions [x0, y0, x1, y1] + scores for one query phrase."""
    import torch

    h, w = image.size[1], image.size[0]
    inputs = gdino_proc(images=image, text=query + ".", return_tensors="pt").to(device)
    with torch.no_grad():
        outputs = gdino(**inputs)
    results = gdino_proc.post_process_grounded_object_detection(
        outputs,
        inputs["input_ids"],
        threshold=region_threshold,
        text_threshold=text_threshold,
        target_sizes=[(h, w)],
    )[0]
    regions = []
    for region, score in zip(results["boxes"].tolist(), results["scores"].tolist()):
        regions.append(
            {
                "region": [round(float(v), 2) for v in region],
                "score": round(float(score), 6),
            }
        )
    return regions


def segment_regions(sam_predictor, image, regions):
    """Union SAM mask for a list of regions; returns a bool numpy array."""
    import numpy as np

    h, w = image.size[1], image.size[0]
    if not regions:
        return np.zeros((h, w), dtype=bool)
    sam_predictor.set_image(np.asarray(image.convert("RGB")))
    union = np.zeros((h, w), dtype=bool)
    for r in regions:
        region = np.array([float(v) for v in r["region"]], dtype=float)
        masks, scores, _logits = sam_predictor.predict(
            box=region, multimask_output=True
        )
        union |= masks[int(np.argmax(scores))]
    return union


def save_mask(mask, path):
    from PIL import Image

    Image.fromarray((mask.astype("uint8") * 255)).save(path)


def save_overlay(image, masks, path):
    """Base image with person tinted green and hands tinted red."""
    import numpy as np
    from PIL import Image

    arr = np.asarray(image.convert("RGB")).astype("float32")
    for name, tint in (("person", (0.0, 200.0, 0.0)), ("hands", (220.0, 0.0, 0.0))):
        m = masks.get(name)
        if m is not None and m.any():
            for c in range(3):
                arr[:, :, c] = np.where(m, 0.55 * arr[:, :, c] + 0.45 * tint[c],
                                         arr[:, :, c])
    Image.fromarray(arr.clip(0, 255).astype("uint8")).save(path)


def resolve_device(requested):
    import torch

    if requested == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if requested == "cuda" and not torch.cuda.is_available():
        raise SystemExit("cuda requested but torch.cuda.is_available() is false")
    return requested


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sam-checkpoint", required=True,
                    help="local SAM 2.1 checkpoint file (sam2.1_hiera_large.pt)")
    ap.add_argument("--sam-config", default="configs/sam2.1/sam2.1_hiera_l.yaml",
                    help="SAM 2.1 config name inside the installed sam2 package")
    ap.add_argument("--gdino-dir", required=True, help="local GroundingDINO snapshot dir")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--device", default="auto", choices=("auto", "cuda", "cpu"))
    ap.add_argument("--phrases", nargs="+", default=list(DEFAULT_PHRASES),
                    choices=sorted(PHRASE_QUERIES))
    ap.add_argument("--region-threshold", type=float, default=0.30)
    ap.add_argument("--text-threshold", type=float, default=0.25)
    ap.add_argument("images", nargs="+")
    args = ap.parse_args(argv)

    from PIL import Image

    device = resolve_device(args.device)
    print(f"device={device}", flush=True)
    gdino_proc, gdino, sam_predictor = load_models(
        args.sam_checkpoint, args.sam_config, args.gdino_dir, device
    )
    os.makedirs(args.out_dir, exist_ok=True)

    records = []
    for path in args.images:
        slug = os.path.splitext(os.path.basename(path))[0]
        image = Image.open(path).convert("RGB")
        w, h = image.size
        entry = {"image": path, "slug": slug, "width": w, "height": h,
                 "phrases": {}}
        masks = {}
        for phrase in args.phrases:
            regions = detect_regions(
                gdino_proc, gdino, image, PHRASE_QUERIES[phrase], device,
                args.region_threshold, args.text_threshold,
            )
            mask = segment_regions(sam_predictor, image, regions)
            masks[phrase] = mask
            stats = mask_stats(mask)
            stats["regions"] = regions
            entry["phrases"][phrase] = stats
            save_mask(mask, os.path.join(args.out_dir, f"{slug}-{phrase}.png"))
        cont = {}
        if "hands" in masks and "person" in masks:
            cont["hands_in_person"] = containment(masks["hands"], masks["person"])
            cont["person_in_hands"] = containment(masks["person"], masks["hands"])
        entry["containment"] = cont
        save_overlay(image, masks, os.path.join(args.out_dir, f"{slug}-overlay.png"))
        records.append(entry)
        hp = entry["phrases"].get("hands", {}).get("pixels", 0)
        pp = entry["phrases"].get("person", {}).get("pixels", 0)
        print(
            f"RESULT slug={slug} size={w}x{h} hands_px={hp} person_px={pp} "
            f"hands_in_person={cont.get('hands_in_person')} "
            f"person_in_hands={cont.get('person_in_hands')}",
            flush=True,
        )

    with open(os.path.join(args.out_dir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump({"device": device, "images": records}, fh, indent=2)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
