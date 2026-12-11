import json, os, hashlib, re
ROOT = os.path.join(os.path.dirname(__file__), "..")
MANIFEST = os.path.join(ROOT, "data", "motion-manifest.public.json")
GALLERY = os.path.join(ROOT, "docs", "motion-gallery.html")

# Non-passing review outcomes must never be published.
BANNED_LABEL_WORDS = ("mismatch", "failed", "inconclusive", "candidate")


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
        # Fingerspelled letters are new publications, not pre-existing alphabet
        # evidence; this PR must not publish any fs-* sign at all.
        assert not a["sign"].startswith("fs-"), a["sign"]
        assert a["sign"] not in ("thank-you", "please", "you", "sleep"), a["sign"]
        assert a["review_label"]
        label = a["review_label"].lower()
        for word in BANNED_LABEL_WORDS:
            assert word not in label, (a["sign"], a["review_label"])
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
    for gone in ("sign-book", "sign-water", "../assets/motion/book/", "../assets/motion/water/"):
        assert gone not in html
    assert "../assets/motion" in html
    # Gallery must not publish fingerspelled letters, the mismatch
    # thank-you clip, or any non-passing review label.
    for gone in ("sign-fs-", "fs-a", "fs-h", "assets/motion/fs-",
                 "sign-thank-you", "assets/motion/thank-you/",
                 "sign-please", "assets/motion/please/",
                 "sign-sleep", "assets/motion/sleep/",
                 "sign-you", "assets/motion/you/"):
        assert gone not in html
    for word in BANNED_LABEL_WORDS:
        assert word not in html.lower(), word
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
