#!/usr/bin/env python3
"""Per-sign public package destinations, generated from data.

Reads (never hardcoded counts):
  data/lexicon/lexicon.v1.json, lexicon.v2.json
  data/motion-manifest.public.json
  data/index-audit.json (audited external figure: live index rows + date)
  docs/ai-vs-rig/scorecards.md (per-card anchors + Reference links)
  docs/sign-clip-production-procedure.md ("Sign build sheets" index anchors)
  docs/reviewed-signs.md (clip release URLs + verdicts; table rows)

Writes:
  docs/packages/sign-<slug>.md (one per reviewed/motion sign)
  docs/reviewed-signs.md (reference dashes filled from scorecard data,
    package column, header counts + stamp from computed numbers)
  README.md (counts paragraph + stamp from computed numbers)
  docs/motion-gallery.html (package link per sign card, idempotent)

Usage: python3 scripts/generate_sign_packages.py [--check]
  --check regenerates in memory and exits 1 on any worktree difference.
"""

import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
V1 = os.path.join(ROOT, "data", "lexicon", "lexicon.v1.json")
V2 = os.path.join(ROOT, "data", "lexicon", "lexicon.v2.json")
MANIFEST = os.path.join(ROOT, "data", "motion-manifest.public.json")
AUDIT = os.path.join(ROOT, "data", "index-audit.json")
SCORECARDS = os.path.join(ROOT, "docs", "ai-vs-rig", "scorecards.md")
PROCEDURE = os.path.join(ROOT, "docs", "sign-clip-production-procedure.md")
REVIEWED = os.path.join(ROOT, "docs", "reviewed-signs.md")
README = os.path.join(ROOT, "README.md")
GALLERY = os.path.join(ROOT, "docs", "motion-gallery.html")
PACKAGES = os.path.join(ROOT, "docs", "packages")

def github_slug(heading):
    """GitHub heading anchor: lowercase, drop punctuation, spaces to hyphens."""
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    return re.sub(r"\s", "-", s)


def parse_scorecards(path, lexicon_order):
    """Return (refmap, anchormap): gloss -> reference URL, gloss -> card anchor.

    A `LO..HI` card token expands along lexicon order (e.g. ONE..NINE), so no
    gloss list lives in this script.
    """
    text = open(path).read()
    refmap, anchormap = {}, {}
    current = []
    for line in text.splitlines():
        m = re.match(r"##\s+(.*)", line)
        if m:
            title = m.group(1).strip()
            token = re.split(r"\s+[-\u2014]\s+", title, maxsplit=1)[0].strip()
            if re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]*(\.\.[A-Z0-9.\-]+)?", token or ""):
                if ".." in token:
                    lo, hi = token.split("..")
                    if lo not in lexicon_order or hi not in lexicon_order:
                        raise SystemExit(f"range {token} outside lexicon order")
                    current = lexicon_order[lexicon_order.index(lo):
                                            lexicon_order.index(hi) + 1]
                else:
                    current = [token]
                anchor = github_slug(title)
                for g in current:
                    anchormap[g] = anchor
            else:
                current = []
            continue
        m = re.match(r"-\s+Reference:\s+.*?(https?://[^\s\)\]]+)", line)
        if m and current:
            for g in current:
                refmap.setdefault(g, m.group(1))
    return refmap, anchormap


def parse_procedure_sheets(path):
    """Return gloss -> build-sheet anchor from the 'Sign build sheets' index."""
    text = open(path).read()
    m = re.search(r"## Sign build sheets\n(.*?)(?=\n## |\Z)", text, re.S)
    index = m.group(1) if m else ""
    sheets = {}
    for label, anchor in re.findall(r"-\s+\[([^\]]+?)\s+build sheet\]\(#([^)]+)\)", index):
        sheets[label.strip()] = anchor
    headings = [github_slug(mm.group(1))
                for mm in re.finditer(r"^##\s+(.*)", text, re.M)]
    for g, a in sheets.items():
        if a not in headings:
            raise SystemExit(f"build sheet anchor #{a} for {g} has no section")
    return sheets


def parse_reviewed_table(path):
    """Parse the reviewed-signs table into header lines + row dicts (in order)."""
    lines = open(path).read().splitlines()
    try:
        start = next(i for i, l in enumerate(lines)
                     if re.match(r"^\|\s*sign\s*\|", l))
    except StopIteration:
        raise SystemExit("reviewed-signs table header not found")
    header = [lines[start], lines[start + 1]]
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.split("|")[1:-1]]
        while len(cells) < 6:
            cells.append("")
        sign, ref, fiona, clip, verdict = cells[0], cells[1], cells[2], cells[3], cells[4]
        mu = re.search(r"\((https?://[^)]+)\)", clip)
        rows.append({"sign": sign, "ref": ref, "fiona": fiona,
                     "clip": clip, "clip_url": mu.group(1) if mu else None,
                     "verdict": verdict})
    if not rows:
        raise SystemExit("reviewed-signs table has no rows")
    return lines, start, header, rows


def lexicon_notes_ref(notes):
    if not notes:
        return None
    m = re.search(r"(https://www\.lifeprint\.com[^\s\)\]]+)", notes)
    if not m:
        return None
    # triage notes sometimes double the path segment
    # (pages-signs/pages-signs/... 404s); the single form loads.
    return m.group(1).rstrip(".").replace("pages-signs/pages-signs/",
                                          "pages-signs/")


def table_cell_url(cell):
    m = re.search(r"\((https?://[^)]+)\)", cell or "")
    return m.group(1) if m else None


def load_data():
    v1 = json.load(open(V1))["signs"]
    v2 = json.load(open(V2))["signs"]
    for s in v1:
        s["_lex"] = "v1"
    for s in v2:
        s["_lex"] = "v2"
    manifest = json.load(open(MANIFEST))
    audit = json.load(open(AUDIT))
    by_gloss = {s["gloss"]: s for s in v1 + v2}
    lexicon_order = [s["gloss"] for s in v1 + v2]
    reviewed = [s for s in v1 if s.get("status") == "ai-reviewed"]
    motion_slugs = sorted({a["sign"] for a in manifest["assets"]})
    motion_views = {}
    for a in manifest["assets"]:
        motion_views.setdefault(a["sign"], []).append(a["view"])
    views_each = {len(sorted(set(v))) for v in motion_views.values()}
    if len(views_each) != 1:
        raise SystemExit(f"motion views not uniform: {views_each}")
    counts = {
        "v1": len(v1), "v2": len(v2),
        "reviewed": len(reviewed),
        "reviewed_clips": sum(1 for s in reviewed if s.get("clip")),
        "motion_signs": len(motion_slugs),
        "motion_views": views_each.pop(),
        "manifest_entries": len(manifest["assets"]),
        "manifest_files": sum(len(a.get("assets", {}))
                              for a in manifest["assets"]),
        "live_index_rows": audit["live_index_rows"],
        "checked": audit["checked"],
    }
    counts["total"] = counts["v1"] + counts["v2"]
    return v1, v2, by_gloss, lexicon_order, reviewed, motion_slugs, \
        motion_views, counts


def build_package_set(reviewed, motion_slugs):
    glosses = {s["gloss"] for s in reviewed}
    glosses.update(slug.upper() for slug in motion_slugs)
    return sorted(glosses)


def package_markdown(gloss, by_gloss, motion_views, refmap, anchormap,
                     sheets, table_clip, table_verdict, table_ref, counts):
    slug = gloss.lower()
    entry = by_gloss.get(gloss, {})
    status = entry.get("status", "no lexicon entry")
    lex = entry.get("_lex", "unlisted") if entry else "unlisted"
    views = sorted(motion_views.get(slug, []))
    lines = [f"# sign package: {gloss}", ""]
    standing = f"Standing: `{status}`"
    if entry:
        standing += f" (lexicon {lex})"
    if views:
        standing += f" \u00b7 motion views: {', '.join(views)}"
    verdict = table_verdict.get(gloss, "")
    if verdict and verdict != "-":
        standing += f" \u00b7 table verdict: {verdict}"
    lines += [standing, ""]
    back = "Back to the [reviewed signs](../reviewed-signs.md)"
    if views:
        back += f" and the [motion gallery](../motion-gallery.html#sign-{slug})"
    lines += [back + ".", ""]
    clip_url = table_clip.get(gloss)
    if clip_url:
        label = os.path.basename(clip_url)
        lines += [f"- clip (engine file): [{label}]({clip_url})"]
    elif views:
        lines += [f"- clip: [motion triple](../motion-gallery.html#sign-{slug}) "
                  "(no fiona .glb release; motion triple in gallery)"]
    elif entry.get("clip"):
        lines += [f"- clip: `{entry['clip']}` (authored path, not released)"]
    else:
        lines += ["- clip: -"]
    if gloss in sheets:
        lines += [f"- build sheet: [{gloss} build sheet]"
                  f"(../sign-clip-production-procedure.md#{sheets[gloss]})"]
    else:
        lines += ["- build sheet: [build sheet index]"
                  "(../sign-clip-production-procedure.md#sign-build-sheets) "
                  "(no per-sign sheet yet)"]
    if gloss in anchormap:
        lines += [f"- scorecard: [{gloss} check results]"
                  f"(../ai-vs-rig/scorecards.md#{anchormap[gloss]})"]
    else:
        lines += ["- scorecard: [scorecards](../ai-vs-rig/scorecards.md) "
                  "(no per-sign card yet)"]
    ref = (refmap.get(gloss) or lexicon_notes_ref(entry.get("notes"))
           or table_ref.get(gloss))
    if ref:
        label = "Lifeprint" if "lifeprint" in ref else "reference"
        lines += [f"- reference: [{label}]({ref})"]
    else:
        lines += ["- reference: -"]
    lines += ["",
              f"_Generated from data by `scripts/generate_sign_packages.py`; "
              f"counts checked {counts['checked']}: {counts['total']} lexicon "
              f"glosses ({counts['v1']} v1 + {counts['v2']} v2)._",
              ""]
    return "\n".join(lines), bool(ref)


def stamp_line(counts, nrows):
    return (f"_counts checked {counts['checked']}: {counts['total']} lexicon "
            f"glosses ({counts['v1']} v1 + {counts['v2']} v2), "
            f"{counts['reviewed_clips']} reviewed fiona clips, {nrows} "
            f"reviewed-signs rows, {counts['motion_signs']} motion signs x "
            f"{counts['motion_views']} views ({counts['manifest_entries']} "
            f"entries, {counts['manifest_files']} files), live index "
            f"{counts['live_index_rows']} rows._")


def sub_once(path, pattern, repl, desc):
    text = open(path).read()
    new, n = re.subn(pattern, repl, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"{desc}: pattern not found exactly once in {path}")
    return new


def render_reviewed_table(header, rows, refmap):
    titles = ["sign", "reference", "Fiona", "clip", "verdict", "package"]
    grid = []
    for r in rows:
        slug = r["sign"].lower()
        ref = r["ref"]
        if ref == "-" and r["sign"] in refmap:
            ref = f"[lifeprint]({refmap[r['sign']]})"
        grid.append([r["sign"], ref, r["fiona"], r["clip"], r["verdict"],
                     f"[package](packages/sign-{slug}.md)"])
    widths = [max([len(t)] + [len(g[i]) for g in grid])
              for i, t in enumerate(titles)]
    pad = lambda cell, w: cell + " " * (w - len(cell))
    out = ["| " + " | ".join(pad(t, w) for t, w in zip(titles, widths)) + " |",
           "| " + " | ".join("-" * max(w, 3) for w in widths) + " |"]
    for g in grid:
        out.append("| " + " | ".join(pad(c, w)
                                     for c, w in zip(g, widths)) + " |")
    return out


def patch_gallery(html, slugs):
    # Strip any previous package lines first (self-healing: a past run may
    # have doubled them), then insert exactly one per article.
    html = re.sub(r"\n[ \t]*<p class=\"package-link\">.*?</p>", "", html)
    def fix(m):
        block, slug, h2 = m.group(0), m.group(2), m.group(3)
        link = f"packages/sign-{slug}.md"
        insert = (f"{h2}\n        <p class=\"package-link\">"
                  f"<a href=\"{link}\">sign package: clip, build sheet, "
                  f"scorecard, reference</a></p>")
        return block.replace(h2, insert, 1)
    return re.sub(r'(<article id="sign-([a-z0-9-]+)"[^>]*>.*?(<h2>.*?</h2>))',
                  fix, html, flags=re.S)


def main():
    check = "--check" in sys.argv
    v1, v2, by_gloss, lexicon_order, reviewed, motion_slugs, motion_views, \
        counts = load_data()
    refmap, anchormap = parse_scorecards(SCORECARDS, lexicon_order)
    sheets = parse_procedure_sheets(PROCEDURE)
    _, start, header, rows = parse_reviewed_table(REVIEWED)
    table_clip = {r["sign"]: r["clip_url"] for r in rows if r["clip_url"]}
    table_verdict = {r["sign"]: r["verdict"] for r in rows}
    table_ref = {r["sign"]: table_cell_url(r["ref"]) for r in rows
                 if table_cell_url(r["ref"])}
    packages = {}
    missing_ref = []
    for gloss in build_package_set(reviewed, motion_slugs):
        md, has_ref = package_markdown(gloss, by_gloss, motion_views, refmap,
                                       anchormap, sheets, table_clip,
                                       table_verdict, table_ref, counts)
        packages[gloss.lower()] = md
        if not has_ref:
            missing_ref.append(gloss)
    if missing_ref:
        raise SystemExit(f"no reference link in data for: {missing_ref}")
    nrows = len(rows)
    nref = sum(1 for r in rows
               if r["ref"] != "-" or r["sign"] in refmap)
    stamp = stamp_line(counts, nrows)

    head_lines = open(REVIEWED).read().splitlines()
    new_table = render_reviewed_table(header, rows, refmap)
    new_reviewed = "\n".join(head_lines[:start] + new_table) + "\n"
    new_reviewed = re.sub(
        r"This fork ships \d+ ai-reviewed signs with engine clips \(\d+\nof \d+ v1 glosses\)",
        f"This fork ships {counts['reviewed']} ai-reviewed signs with engine "
        f"clips ({counts['reviewed']}\nof {counts['v1']} v1 glosses)",
        new_reviewed, count=1)
    new_reviewed = re.sub(
        r"December denominator is the live index \(\d+ rows\)",
        f"December denominator is the live index "
        f"({counts['live_index_rows']} rows)", new_reviewed, count=1)
    new_reviewed = re.sub(
        r"\w+ signs carry a reference link beside the rig still and\nclip\.",
        f"{'Every row' if nref == nrows else f'{nref} of {nrows} rows'} "
        f"carries a reference link beside the rig still and\nclip.",
        new_reviewed, count=1)
    new_reviewed = re.sub(r"_counts checked [\s\S]*?_\n", stamp + "\n",
                          new_reviewed, count=1)
    for pat in [r"ships \d+ ai-reviewed", r"live index \(\d+ rows\)",
                r"carries a reference link", r"_counts checked "]:
        if not re.search(pat, new_reviewed):
            raise SystemExit(f"reviewed-signs update lost pattern: {pat}")

    new_readme = sub_once(
        README,
        r"the two lexicons hold \d+ glosses, \d+ v1 and \d+ v2\. "
        r"\d+ v1 signs have reviewed engine clips",
        f"the two lexicons hold {counts['total']} glosses, {counts['v1']} v1 "
        f"and {counts['v2']} v2. {counts['reviewed']} v1 signs have reviewed "
        f"engine clips", "readme lexicon counts")
    new_readme = sub_once(
        README, r"\(\d+-row table\)", f"({nrows}-row table)",
        "readme table rows")
    new_readme = sub_once(
        README,
        r"\d+ fiona signs x \d+ views \(\d+ entries, \d+ files\); "
        r"the live index serves \d+ rows\.",
        f"{counts['motion_signs']} fiona signs x {counts['motion_views']} "
        f"views ({counts['manifest_entries']} entries, "
        f"{counts['manifest_files']} files); the live index serves "
        f"{counts['live_index_rows']} rows.",
        "readme manifest counts")
    new_readme = sub_once(
        README, r"_counts checked [\s\S]*?_\n", stamp + "\n", "readme stamp")

    new_gallery = patch_gallery(open(GALLERY).read(), motion_slugs)

    outputs = {os.path.join(PACKAGES, f"sign-{s}.md"): md
               for s, md in packages.items()}
    outputs[REVIEWED] = new_reviewed
    outputs[README] = new_readme
    outputs[GALLERY] = new_gallery
    if check:
        bad = [p for p, want in outputs.items()
               if not (os.path.exists(p) and open(p).read() == want)]
        if bad:
            raise SystemExit(f"--check: stale outputs: {bad}")
        print(f"CHECK OK: {len(packages)} packages, table, readme, gallery")
        return
    os.makedirs(PACKAGES, exist_ok=True)
    for p, want in outputs.items():
        old = open(p).read() if os.path.exists(p) else None
        if old != want:
            open(p, "w").write(want)
            print(f"wrote {os.path.relpath(p, ROOT)}")
    print(f"DONE: {len(packages)} packages; rows={nrows} refs={nref}; "
          f"stamp {counts['checked']}")


main()


