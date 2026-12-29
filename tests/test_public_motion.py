import json, os, hashlib, re
ROOT = os.path.join(os.path.dirname(__file__), "..")
MANIFEST = os.path.join(ROOT, "data", "motion-manifest.public.json")
GALLERY = os.path.join(ROOT, "docs", "motion-gallery.html")

# Non-passing review outcomes must never be published.
BANNED_LABEL_WORDS = ("mismatch", "failed", "inconclusive", "candidate")
ALLOWED_SIGNS = {"what", "false", "fs-r", "how-many", "hello", "friend", "yes", "hi", "line", "learn", "load", "me", "self", "sorry", "welcome", "must"}
ALLOWED_FS = {"fs-r"}
EXPECTED_LABEL = "ai visual match vs supplied reference"
# Signs whose published state is staged rather than ai-reviewed carry their
# own accurate label instead of the default ai-match label.
EXPECTED_LABEL_BY_SIGN = {"must": "staged start wrist pick 14.5, v1 pre-sweep end, no ai review"}
EXPECTED_KIND = {"what": "two-handed sign", "how-many": "two-handed sign",
                 "false": "one-handed sign", "hello": "one-handed sign", "friend": "two-handed sign", "yes": "one-handed sign", "fs-r": "letter", "hi": "one-handed sign", "line": "one-handed sign", "learn": "two-handed sign", "load": "two-handed sign", "me": "one-handed sign", "self": "one-handed sign", "sorry": "one-handed sign", "welcome": "one-handed sign", "must": "one-handed sign"}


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
        assert a["sign"] in ALLOWED_SIGNS, a["sign"]
        assert a["sign"] not in ("book", "water", "tired")
        assert a["host"] == "fiona"
        # Only fs-r may be published as a fingerspelled letter.
        if a["sign"].startswith("fs-"):
            assert a["sign"] in ALLOWED_FS, a["sign"]
        assert a["sign"] not in ("fs-a", "fs-h", "fs-j", "fs-o", "fs-q")
        assert a["sign"] not in ("thank-you", "please", "you", "sleep"), a["sign"]
        assert a["review_label"] == EXPECTED_LABEL_BY_SIGN.get(a["sign"], EXPECTED_LABEL), (a["sign"], a["review_label"])
        assert a["kind"] == EXPECTED_KIND[a["sign"]], (a["sign"], a["kind"])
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
    assert {a["sign"] for a in m["assets"]} == ALLOWED_SIGNS
    views = {(a["sign"], a["view"]) for a in m["assets"]}
    expected_views = {(s, v) for s in ALLOWED_SIGNS for v in ("front", "front-close", "side")}
    assert views == expected_views
    for sign in ALLOWED_SIGNS:
        assert {(a["sign"], a["view"]) for a in m["assets"] if a["sign"] == sign} == {
            (sign, "front"), (sign, "front-close"), (sign, "side")}
    assert "human review pending" not in blob.lower()
    assert "human review" not in blob.lower()
    for match in re.findall(r"sign-(fs-[a-z])", open(GALLERY).read()):
        assert match in ALLOWED_FS, match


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
    assert "human review pending" not in html.lower()
    assert "human review" not in html.lower()
    # Gallery must not publish non-accepted fingerspelled letters, the mismatch
    # thank-you clip, or any non-passing review label.
    for gone in ("fs-a", "fs-h", "fs-j", "fs-o", "fs-q",
                 "sign-fs-a", "sign-fs-h", "sign-fs-j", "sign-fs-o", "sign-fs-q",
                 "assets/motion/fs-a", "assets/motion/fs-h",
                 "assets/motion/fs-j", "assets/motion/fs-o", "assets/motion/fs-q",
                 "sign-thank-you", "assets/motion/thank-you/",
                 "sign-please", "assets/motion/please/",
                 "sign-sleep", "assets/motion/sleep/",
                 "sign-you", "assets/motion/you/",
                 "sign-build", "sign-dependency", "sign-stop", "sign-five",
                 "sign-three", "sign-understand",
                 "assets/motion/build/", "assets/motion/dependency/",
                 "assets/motion/stop/", "assets/motion/five/",
                 "assets/motion/three/", "assets/motion/understand/"):
        assert gone not in html, gone
    for word in BANNED_LABEL_WORDS:
        assert word not in html.lower(), word
    for match in re.findall(r"sign-(fs-[a-z])", html):
        assert match in ALLOWED_FS, match
    for match in re.findall(r"assets/motion/(fs-[a-z])/", html):
        assert match in ALLOWED_FS, match
    assert "sign-fs-r" in html
    assert "two-handed" in html
    card = re.search(r'<article id="sign-what".*?</article>', html, re.S).group(0)
    assert "two-handed" in card
    assert "front" in card and "side" in card
    assert "front-close" in card
    # front-close must be first view block per sign
    for sign in ALLOWED_SIGNS:
        art = re.search(r'<article id="sign-' + re.escape(sign) + r'".*?</article>', html, re.S).group(0)
        assert 'data-view="front-close"' in art, sign
        assert 'data-view="front"' in art, sign
        assert 'data-view="side"' in art, sign
        assert art.index('data-view="front-close"') < art.index('data-view="front"'), sign
        assert art.count('data-view=') == 3, sign
    for sign in ("what", "how-many"):
        art = re.search(r'<article id="sign-' + re.escape(sign) + r'".*?</article>', html, re.S).group(0)
        assert "two-handed" in art, sign
    art_false = re.search(r'<article id="sign-false".*?</article>', html, re.S).group(0)
    assert "one-handed" in art_false
    art_fsr = re.search(r'<article id="sign-fs-r".*?</article>', html, re.S).group(0)
    assert "letter" in art_fsr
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
