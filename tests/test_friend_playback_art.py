"""fiona friend hero: motion.webp + poster.webp, counts-checked stamp."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MOTION = ROOT / "assets" / "motion" / "friend" / "fiona" / "front" / "motion.webp"
POSTER = ROOT / "assets" / "motion" / "friend" / "fiona" / "front" / "poster.webp"
README = ROOT / "README.md"


def test_hero_files_exist_and_are_valid_images():
    for path in (MOTION, POSTER):
        assert path.is_file(), path
        img = Image.open(path)
        img.load()
        assert img.size == (960, 540), (path, img.size)


def test_picture_fallback_order_motion_before_poster():
    text = README.read_text()
    webp_at = text.index("assets/motion/friend/fiona/front/motion.webp")
    poster_at = text.index("assets/motion/friend/fiona/front/poster.webp")
    assert webp_at < poster_at, "motion webp source must precede poster fallback"
    assert "<picture>" in text and "<source" in text and "<img" in text


def test_counts_checked_stamp():
    import json

    text = README.read_text()
    audit = json.loads((ROOT / "data" / "index-audit.json").read_text())
    assert f"counts checked {audit['checked']}" in text
    for token in (
        "176 lexicon glosses",
        "22 reviewed",
        "33 reviewed-signs rows",
        "16 motion signs",
        "140 rows",
    ):
        assert token in text, token
