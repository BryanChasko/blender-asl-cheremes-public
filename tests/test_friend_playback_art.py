"""friend playback index art: transparency, contrast manifest, fallback order."""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
PNG = ASSETS / "friend-playback-index.png"
WEBP = ASSETS / "friend-playback-index.webp"
A11Y = ASSETS / "friend-playback-index.a11y.json"
README = ROOT / "README.md"

# text-region boxes (x0, y0, x1, y1) on the final canvas, kept inside the
# opaque card backings so the backdrop alpha there must be 255
TEXT_REGIONS = {
    "kicker": (72, 106, 900, 140),
    "title": (72, 168, 1200, 280),
    "subtitle": (72, 316, 1300, 356),
    "host_name": (150, 420, 650, 480),
    "caption": (100, 1100, 400, 1160),
    "frame_pill": (350, 1100, 480, 1160),
    "footer": (200, 4270, 800, 4310),
}


def _corner_alphas(img):
    a = img.getchannel("A")
    w, h = img.size
    return [a.getpixel(p) for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]]


def test_png_webp_are_rgba_with_transparent_corners():
    for path in (PNG, WEBP):
        img = Image.open(path)
        assert img.mode == "RGBA", (path, img.mode)
        assert img.size == (2052, 4364)
        extrema = img.getchannel("A").getextrema()
        assert extrema[0] == 0 and extrema[1] == 255, (path, extrema)
        assert _corner_alphas(img) == [0, 0, 0, 0], path


def test_picture_fallback_order_webp_before_png():
    text = README.read_text()
    webp_at = text.index("friend-playback-index.webp")
    png_at = text.index("friend-playback-index.png")
    assert webp_at < png_at, "webp source must precede png fallback"
    assert "<picture>" in text and "<source" in text and "<img" in text


def test_a11y_manifest_thresholds_and_no_private_paths():
    raw = A11Y.read_text()
    assert "home/bryanchasko" not in raw
    data = json.loads(raw)
    assert data["dimensions"] == [2052, 4364]
    assert data["all_contrast_pass"] is True
    assert data["text_bg_alpha_ok"] is True
    assert data["palette"], "palette must be present"
    for row in data["contrast"]:
        need = 3.0 if row["kind"] == "large" else 4.5
        assert row["ratio"] >= need, row
        assert row["pass"] is True, row
        assert row["bg_alpha_min"] == 255, row
        assert row["bg_alpha_ok"] is True, row
    for key in ("png", "webp"):
        info = data["alpha_checks"][key]
        assert info["mode"] == "RGBA"
        assert info["corners_alpha"] == [0, 0, 0, 0]


def test_text_regions_have_opaque_background():
    img = Image.open(PNG)
    a = img.getchannel("A")
    for name, (x0, y0, x1, y1) in TEXT_REGIONS.items():
        vals = [a.getpixel((x, y)) for y in range(y0, y1) for x in range(x0, x1)]
        assert min(vals) == 255, (name, min(vals))
