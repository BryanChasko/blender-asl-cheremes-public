import json, os, hashlib, re
ROOT = os.path.join(os.path.dirname(__file__), "..")
MANIFEST = os.path.join(ROOT, "data", "motion-manifest.public.json")
GALLERY = os.path.join(ROOT, "docs", "motion-gallery.html")

def load():
    return json.load(open(MANIFEST))

def test_manifest_public_safe():
    m = load()
    assert m["host_only"] is True
    blob = open(MANIFEST).read()
    assert "/home/" not in blob
    assert "/tmp/" not in blob
    assert "asl-reference-audit" not in blob
    assert "candidate-references" not in blob
    assert "reference-still" not in blob.lower()
    assert "composite" not in blob.lower()
    assert "authoring" not in blob.lower()
    assert "contact-sheet" not in blob.lower()
    assert "contact sheet" not in blob.lower()
    assert "/book/" not in blob and "/water/" not in blob and "/tired/" not in blob
    for name in ("cristine", "grace", "maya"):
        assert name not in blob.lower(), name
    for a in m["assets"]:
        assert a["host_only"] is True
        assert a["sign"] not in ("book", "water", "tired")
        assert a["host"] == "fiona"
        assert not a["sign"].startswith("fs-") or a["sign"] in ("fs-a", "fs-h")
        assert a["review_label"]
        if a["sign"].startswith("fs-"):
            assert a["kind"] == "letter"
            assert a["host_only"] is True
        assert set(a.keys()) <= {"sign","host","view","host_only","width","height","frames","assets","kind","review_label"}
        for kind, meta in a["assets"].items():
            assert meta["path"].startswith("assets/motion/")
            assert os.path.exists(os.path.join(ROOT, meta["path"]))
            data = open(os.path.join(ROOT, meta["path"]), "rb").read()
            assert len(data) == meta["bytes"]
            assert hashlib.sha256(data).hexdigest() == meta["sha256"]

def test_gallery_links_and_attrs():
    assert os.path.exists(GALLERY)
    html = open(GALLERY).read()
    assert "prefers-reduced-motion" in html
    assert 'loading="lazy"' in html
    assert "aria-pressed" in html
    assert "<button" in html
    assert "image/webp" in html
    assert "Review:" in html
    assert "ai_reviewed candidate, not final" in html
    for gone in ("sign-book", "sign-water", "../assets/motion/book/", "../assets/motion/water/"):
        assert gone not in html
    assert html.count("ai_reviewed candidate, not final") >= 1
    assert "../assets/motion" in html
    m = load()
    for a in m["assets"]:
        for meta in a["assets"].values():
            assert "../" + meta["path"] in html
    for bad in ["/home/", "/tmp/", "candidate-references", "composite", "contact sheet",
                "authoring", "contact-sheet", "reference-still", "asl-reference-audit"]:
        assert bad not in html.lower()
    for name in ("cristine", "grace", "maya"):
        assert name not in html.lower(), name
    for gone in ("sign-tired", "../assets/motion/tired/", "../assets/motion/book/",
                 "../assets/motion/water/"):
        assert gone not in html
