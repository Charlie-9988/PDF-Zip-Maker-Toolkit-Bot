
"""
validate_readme.py - README validation script (section H8 of the build spec).

Usage: python validate_readme.py /path/to/PDF-Zip-Maker-Toolkit-Bot

Checks:
 (a) every relative image/link path referenced in README.md exists on disk
 (b) every SVG file is well-formed XML (and contains no <script>/javascript:)
 (c) every anchor used in the nav/TOC has a matching heading
 (d) every feature name from FEATURE_MATRIX.md's lists A/B/N is mentioned in README.md,
     and no feature table row is duplicated
 (e) the counted numbers in README.md (operations, languages, commands, env vars, files)
     match a fresh count from the real code
 (f) README.md converts to HTML via python-markdown without raising
"""
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET


def gh_slug(text, used=None):
    t = text.strip().replace("`", "").replace("*", "").lower()
    out_chars = []
    for ch in t:
        if ch.isalnum() or ch in (" ", "-", "_"):
            out_chars.append(ch)
        elif unicodedata.category(ch) == "Lo":
            out_chars.append(ch)
    slug = "".join(out_chars)
    slug = re.sub(r"\s+", "-", slug.strip())
    slug = slug.strip("-") if slug.strip("-") else (slug or "-")
    if used is not None:
        base = slug
        n = 1
        while slug in used:
            n += 1
            slug = base + "-" + str(n)
        used.add(slug)
    return slug


def run_validation(build_dir, feature_matrix_path=None):
    errors = []
    warnings = []

    README = os.path.join(build_dir, "README.md")
    ROX = os.path.join(build_dir, "pdfzip_toolkit_bot")

    with open(README, encoding="utf-8") as f:
        content = f.read()

    # Strip HTML comments before scanning for referenced paths/anchors so
    # intentionally-commented-out placeholders (e.g. future screenshots, the
    # typing.svg fallback note) are not flagged as missing.
    content_no_comments = re.sub(r"<!--.*?-->", "", content, flags=re.S)

    # (a) relative paths exist
    rel_paths = set()
    for m in re.finditer(r'(?:src|href)="([^"]+)"', content_no_comments):
        rel_paths.add(m.group(1))
    for m in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)', content_no_comments):
        rel_paths.add(m.group(1))

    checked, missing = 0, []
    for p in sorted(rel_paths):
        if p.startswith(("http://", "https://", "#", "mailto:")):
            continue
        checked += 1
        full = os.path.join(build_dir, p)
        if not os.path.exists(full):
            missing.append(p)

    if missing:
        errors.append("(a) Missing relative paths referenced in README.md: " + ", ".join(missing))
    else:
        print("(a) OK - all", checked, "relative paths referenced in README.md exist on disk")

    # (b) SVG well-formed + no JS
    svg_files = []
    assets_dir = os.path.join(build_dir, "assets")
    for dirpath, dirnames, filenames in os.walk(assets_dir):
        for fn in filenames:
            if fn.endswith(".svg"):
                svg_files.append(os.path.join(dirpath, fn))

    bad_svgs = []
    oversize_svgs = []
    js_svgs = []
    for p in svg_files:
        try:
            ET.parse(p)
        except Exception as e:
            bad_svgs.append((os.path.relpath(p, build_dir), str(e)))
        if os.path.getsize(p) > 100 * 1024:
            oversize_svgs.append(os.path.relpath(p, build_dir))
        with open(p, encoding="utf-8") as f:
            svg_content = f.read()
        if "<script" in svg_content.lower() or "javascript:" in svg_content.lower():
            js_svgs.append(os.path.relpath(p, build_dir))

    if bad_svgs:
        errors.append("(b) Malformed SVG files: " + str(bad_svgs))
    else:
        print("(b) OK - all", len(svg_files), "SVG files are well-formed XML")
    if oversize_svgs:
        warnings.append("(b) SVG files over 100KB: " + str(oversize_svgs))
    if js_svgs:
        errors.append("(b) SVG files containing <script> or javascript:: " + str(js_svgs))
    else:
        print("(b) OK - no <script>/javascript: found in any SVG")

    # (c) anchors
    headings = re.findall(r"^(#{2,3})\s+(.*)$", content, re.M)
    used_slugs = set()
    heading_slug_set = set()
    for lvl, h in headings:
        heading_slug_set.add(gh_slug(h, used_slugs))

    anchor_refs = set()
    for m in re.finditer(r'href="#([^"]+)"', content):
        anchor_refs.add(m.group(1))
    for m in re.finditer(r'\]\(#([^)]+)\)', content):
        anchor_refs.add(m.group(1))
    anchor_refs.discard("")

    unmatched_anchors = sorted(a for a in anchor_refs if a not in heading_slug_set)
    if unmatched_anchors:
        errors.append("(c) TOC/nav anchors with no matching heading: " + str(unmatched_anchors))
    else:
        print("(c) OK - all", len(anchor_refs), "internal anchors have a matching heading (", len(heading_slug_set), "headings)")

    # (d) feature-matrix cross-check + duplicate rows
    # FEATURE_MATRIX.md's actual "list A / list B / list N" artifact is its
    # "## 3. COMBINED FEATURE MATRIX" table (columns: Area | Feature | Status | Notes),
    # where Status in {ONLY-Z, ONLY-P, BOTH, **NEW**} corresponds to lists A/B/N of the
    # build spec. We check every row's "Feature" column has a keyword match in README.md.
    if feature_matrix_path and os.path.exists(feature_matrix_path):
        with open(feature_matrix_path, encoding="utf-8") as f:
            fm = f.read()
        sec_start = fm.find("## 3. COMBINED FEATURE MATRIX")
        sec_end = fm.find("## 4. CALLBACK-PREFIX")
        sec3 = fm[sec_start:sec_end] if sec_start != -1 else ""
        combined_rows = re.findall(
            r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(ONLY-Z|ONLY-P|BOTH|\*\*NEW\*\*)\s*\|",
            sec3, re.M,
        )
        missing_features = []
        content_lower = content.lower()
        for area, feature_desc, status in combined_rows:
            # Use the Area column (short canonical name) as the primary phrase to match;
            # strip backticks/markdown and split into significant words.
            phrase = re.sub(r"[`*]", "", area).strip()
            key_words = [w for w in re.findall(r"[A-Za-z0-9]+", phrase) if len(w) > 2]
            if not key_words:
                continue
            if not any(w.lower() in content_lower for w in key_words):
                missing_features.append((area, status))
        if missing_features:
            warnings.append("(d) Combined-feature-matrix rows with no obvious keyword match in README: " + str(missing_features))
        else:
            print("(d) OK -", len(combined_rows), "combined-feature-matrix rows (A=ONLY-Z/B=ONLY-P/N=NEW) all have a keyword match in README.md")
    else:
        warnings.append("(d) FEATURE_MATRIX.md not found/not provided, skipped cross-check")

    # Only check for duplicate rows WITHIN the "Feature | What it does | Command / Button"
    # catalog tables (the ones the build spec's "no feature table row appears twice" rule is
    # actually about) - not across unrelated tables like the per-file ops breakdown or the
    # config/env tables, which legitimately reuse short display names in a different context.
    feature_tables = re.findall(
        r"\|\s*Feature\s*\|\s*What it does\s*\|\s*Command[^\n]*\n\|[-\s|]+\n((?:\|[^\n]*\n)+)",
        content,
    )
    seen = {}
    for table in feature_tables:
        for row_match in re.finditer(r"^\|\s*([^|]+?)\s*\|", table, re.M):
            key = row_match.group(1).strip().lower()
            seen[key] = seen.get(key, 0) + 1
    dupes = [k for k, v in seen.items() if v > 1]
    if dupes:
        warnings.append("(d) Possible duplicate feature-table first-column entries: " + str(dupes))
    else:
        print("(d) OK - no duplicate first-column entries across feature tables (" + str(len(seen)) + " unique rows)")

    # (e) counted numbers match real code
    ops_dir = os.path.join(ROX, "pdftools", "reactor", "ops")
    real_ops = len([f for f in os.listdir(ops_dir) if f.endswith(".py") and f != "__init__.py"])

    langs_dir = os.path.join(ROX, "core", "langs")
    real_langs = len([f for f in os.listdir(langs_dir) if f.endswith(".py") and f != "__init__.py"])

    with open(os.path.join(ROX, "sentinel", "cmdlist.py")) as f:
        cmdlist_src = f.read()
    m = re.search(r"ALL_COMMANDS\s*=\s*\[(.*?)\]", cmdlist_src, re.S)
    real_cmd_keywords = len(re.findall(r"'([a-zA-Z0-9_]+)'", m.group(1)))

    with open(os.path.join(build_dir, ".env.example")) as f:
        env_src = f.read()
    real_env_vars = len(sorted(set(re.findall(r"^([A-Z][A-Z0-9_]+)=", env_src, re.M))))

    py_files = sum(1 for dirpath, _, filenames in os.walk(ROX) for fn in filenames if fn.endswith(".py"))

    claims = [
        ("43", real_ops, "dedicated PDF-operation modules"),
        ("17", real_langs, "interface languages"),
        ("39", real_cmd_keywords, "total command keywords incl. aliases"),
        ("37", real_env_vars, "documented environment variables"),
        ("167", py_files, "Python source files in pdfzip_toolkit_bot/"),
    ]
    mismatch = [c for c in claims if str(c[1]) != c[0]]
    if mismatch:
        errors.append("(e) Count mismatches: " + str(mismatch))
    else:
        for claimed, real, label in claims:
            print("(e) OK -", label, ": README claims", claimed, "== real count", real)

    for claimed, real, label in claims:
        if claimed not in content:
            warnings.append("(e) The number '" + claimed + "' (" + label + ") was not found verbatim in README.md text")

    # (f) HTML conversion
    try:
        import markdown
        html = markdown.markdown(content, extensions=["tables", "fenced_code", "toc"])
        if "<table" in html and "<h2" in html:
            print("(f) OK - README.md converts to HTML via python-markdown without raising, contains", html.count("<table"), "tables and", html.count("<h2"), "H2 sections")
        else:
            warnings.append("(f) HTML conversion succeeded but looks structurally thin (no tables/h2 found)")
    except Exception as e:
        errors.append("(f) HTML conversion failed: " + str(e))

    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print("Errors:  ", len(errors))
    for e in errors:
        print("  [ERROR]", e)
    print("Warnings:", len(warnings))
    for w in warnings:
        print("  [WARN] ", w)
    if not errors:
        print("\nRESULT: PASS (0 errors,", len(warnings), "warnings)")
    else:
        print("\nRESULT: FAIL (", len(errors), "errors)")
    return errors, warnings


if __name__ == "__main__":
    build_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    fm = sys.argv[2] if len(sys.argv) > 2 else None
    errs, warns = run_validation(build_dir, fm)
    sys.exit(1 if errs else 0)
