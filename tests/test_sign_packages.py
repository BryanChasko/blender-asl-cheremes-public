"""Per-sign package destinations stay generated from data (issue #31).

- scripts/generate_sign_packages.py --check must pass (no hand drift).
- Every lexicon ai-reviewed gloss and every motion-manifest sign must have
  docs/packages/sign-<slug>.md with four artifact links.
- Every relative link + #anchor in a package must resolve to a real file
  and a real section in this repo.
- No table dash may remain where the scorecards carry a reference.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
PACKAGES = os.path.join(ROOT, "docs", "packages")
REVIEWED = os.path.join(ROOT, "docs", "reviewed-signs.md")
GENERATOR = os.path.join(ROOT, "scripts", "generate_sign_packages.py")


def lexicon_order():
    v1 = json.load(open(os.path.join(ROOT, "data", "lexicon",
                                      "lexicon.v1.json")))["signs"]
    v2 = json.load(open(os.path.join(ROOT, "data", "lexicon",
                                      "lexicon.v2.json")))["signs"]
    return [s["gloss"] for s in v1 + v2]


def github_slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    return re.sub(r"\s", "-", s)


def md_anchors(path):
    text = open(path).read()
    out = set()
    for m in re.finditer(r"^#{1,6}\s+(.*)", text, re.M):
        out.add(github_slug(m.group(1)))
    return out


def scorecard_refs():
    """Gloss -> reference URL for every card carrying a Reference link."""
    order = lexicon_order()
    text = open(os.path.join(ROOT, "docs", "ai-vs-rig",
                             "scorecards.md")).read()
    refs, current = {}, []
    for line in text.splitlines():
        m = re.match(r"##\s+(.*)", line)
        if m:
            token = re.split(r"\s+[-\u2014]\s+", m.group(1).strip(),
                             maxsplit=1)[0]
            if re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]*(\.\.[A-Z0-9.\-]+)?",
                            token or ""):
                if ".." in token:
                    lo, hi = token.split("..")
                    current = order[order.index(lo):order.index(hi) + 1]
                else:
                    current = [token]
            else:
                current = []
            continue
        m = re.match(r"-\s+Reference:\s+.*?(https?://[^\s\)\]]+)", line)
        if m and current:
            for g in current:
                refs.setdefault(g, m.group(1))
    return refs


def package_set():
    v1 = json.load(open(os.path.join(ROOT, "data", "lexicon",
                                      "lexicon.v1.json")))["signs"]
    manifest = json.load(open(os.path.join(ROOT, "data",
                                           "motion-manifest.public.json"))
                         )["assets"]
    glosses = {s["gloss"] for s in v1 if s.get("status") == "ai-reviewed"}
    glosses.update(a["sign"].upper() for a in manifest)
    return glosses


def test_generator_check_passes():
    r = subprocess.run([sys.executable, GENERATOR, "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout


def test_every_reviewed_sign_has_package():
    missing = [g for g in package_set()
               if not os.path.exists(os.path.join(PACKAGES,
                                                  f"sign-{g.lower()}.md"))]
    assert missing == []


def test_package_links_resolve():
    anchors = {
        "sign-clip-production-procedure.md":
            md_anchors(os.path.join(ROOT, "docs",
                                    "sign-clip-production-procedure.md")),
        "scorecards.md":
            md_anchors(os.path.join(ROOT, "docs", "ai-vs-rig",
                                    "scorecards.md")),
        "motion-gallery.html":
            set(re.findall(r'id="(sign-[a-z0-9-]+)"',
                           open(os.path.join(ROOT, "docs",
                                             "motion-gallery.html")).read())),
        "reviewed-signs.md": set(),
    }
    bad = []
    for fname in sorted(os.listdir(PACKAGES)):
        if not fname.endswith(".md"):
            continue
        body = open(os.path.join(PACKAGES, fname)).read()
        assert "- clip" in body and "- build sheet" in body \
            and "- scorecard" in body and "- reference" in body, fname
        for m in re.finditer(r"\]\(([^)]+)\)", body):
            url = m.group(1)
            if url.startswith("http"):
                assert url.startswith("https://"), (fname, url)
                continue
            assert not url.startswith("/"), (fname, url)
            target, _, anchor = url.partition("#")
            base = os.path.basename(target) if target else None
            if target:
                full = os.path.normpath(os.path.join(PACKAGES, target))
                if not os.path.exists(full):
                    bad.append((fname, url))
                    continue
            if anchor and base in anchors and \
                    anchor not in anchors[base]:
                bad.append((fname, url))
    assert bad == []


def test_gallery_package_links_point_at_packages():
    manifest = json.load(open(os.path.join(ROOT, "data",
                                           "motion-manifest.public.json")))
    html = open(os.path.join(ROOT, "docs", "motion-gallery.html")).read()
    for slug in sorted({a["sign"] for a in manifest["assets"]}):
        assert f"packages/sign-{slug}.md" in html, slug
        assert os.path.exists(os.path.join(ROOT, "docs", "packages",
                                           f"sign-{slug}.md")), slug


def test_gallery_one_package_link_per_article():
    html = open(os.path.join(ROOT, "docs", "motion-gallery.html")).read()
    segments = re.split(r"(?=<article )", html)[1:]
    assert len(segments) > 0
    for seg in segments:
        body = seg[:seg.find("</article>")]
        slug = re.match(r'<article id="sign-([a-z0-9-]+)"', seg).group(1)
        links = re.findall(r'<p class="package-link">', body)
        assert len(links) == 1, (slug, len(links))
        assert f"packages/sign-{slug}.md" in body, slug


def table_rows():
    return [line for line in open(REVIEWED).read().splitlines()
            if line.startswith("|") and not line.startswith("| sign")
            and not re.match(r"^\|[\s\-|]+\|\s*$", line)]


def test_no_dash_where_scorecard_has_reference():
    refs = scorecard_refs()
    assert len(refs) > 0
    rows = table_rows()
    assert len(rows) > 0
    dashed = []
    for row in rows:
        cells = [c.strip() for c in row.split("|")[1:-1]]
        if cells[1] == "-" and cells[0] in refs:
            dashed.append(cells[0])
    assert dashed == []


def test_table_reference_matches_scorecard_url():
    """A filled reference must equal the scorecard's URL, not just exist."""
    refs = scorecard_refs()
    mismatched = []
    for row in table_rows():
        cells = [c.strip() for c in row.split("|")[1:-1]]
        gloss, ref = cells[0], cells[1]
        if gloss not in refs:
            continue
        m = re.search(r"\((https?://[^)]+)\)", ref)
        if not m or m.group(1) != refs[gloss]:
            mismatched.append((gloss, ref, refs[gloss]))
    assert mismatched == []
