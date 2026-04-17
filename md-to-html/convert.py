#!/usr/bin/env python3
"""Convert Obsidian Markdown to polished HTML using pandoc + pre-built templates."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
TEMPLATES_DIR = SCRIPT_DIR / "templates"

# ---------------------------------------------------------------------------
# 1. Frontmatter extraction
# ---------------------------------------------------------------------------

def extract_frontmatter(text: str) -> tuple[dict, str]:
    """Strip YAML frontmatter, return (metadata_dict, body)."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    raw = text[3:end].strip()
    meta = {}
    for line in raw.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            val = val.strip().strip('"').strip("'")
            # Handle YAML lists like [a, b, c]
            if val.startswith("[") and val.endswith("]"):
                val = [v.strip().strip('"').strip("'") for v in val[1:-1].split(",")]
            meta[key.strip()] = val
    body = text[end + 4:].strip()
    return meta, body


# ---------------------------------------------------------------------------
# 2. Obsidian-specific preprocessing
# ---------------------------------------------------------------------------

def preprocess(md: str) -> tuple[str, bool]:
    """Transform Obsidian syntax → standard Markdown. Returns (text, has_math)."""
    # Remove Obsidian comments %%...%%
    md = re.sub(r"%%.*?%%", "", md, flags=re.DOTALL)

    # Wikilinks with display text [[target|display]] → display
    md = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", md)
    # Plain wikilinks [[target]] → target
    md = re.sub(r"\[\[([^\]]+)\]\]", r"\1", md)

    # Embeds ![[...]] → italic reference
    md = re.sub(r"!\[\[([^\]]+)\]\]", r"*[embedded: \1]*", md)

    # Task checkboxes
    md = md.replace("- [x] ", "- ☑ ").replace("- [ ] ", "- ☐ ")

    # Detect math
    has_math = bool(re.search(r"(?<!\$)\$(?!\$).+?\$(?!\$)", md)) or "$$" in md

    return md, has_math


# ---------------------------------------------------------------------------
# 3. Style auto-detection
# ---------------------------------------------------------------------------

def detect_style(meta: dict, body: str) -> str:
    """Pick a style based on content signals."""
    doc_type = meta.get("type", "")
    if doc_type in ("critique", "review", "peer-review"):
        return "academic"

    lower = body.lower()
    if any(s in lower for s in ["## abstract", "## findings", "## methodology",
                                 "## references", "\\section{", "\\begin{document}"]):
        return "academic"
    if any(s in lower for s in ["## status", "## key documents", "- [x]", "- [ ]"]):
        return "report"

    # Count headers vs prose
    headers = len(re.findall(r"^#{1,3}\s", body, re.MULTILINE))
    words = len(body.split())
    if words > 1500 and headers < 6:
        return "magazine"

    if words < 400:
        return "minimal"

    return "report"


# ---------------------------------------------------------------------------
# 4. Metadata → HTML fragments
# ---------------------------------------------------------------------------

def meta_html(meta: dict, style: str) -> dict:
    """Produce HTML fragments for template placeholders from metadata."""
    # Title: from meta or first H1
    title = meta.get("title", "")
    date = meta.get("critique-date", meta.get("date", meta.get("created", "")))
    source = meta.get("source", "")
    if isinstance(source, list):
        source = ", ".join(source)
    tags = meta.get("tags", [])
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]

    # Profile / groups for critiques
    profile = meta.get("profile", "")
    groups = meta.get("groups-run", [])
    if isinstance(groups, str):
        groups = [g.strip() for g in groups.split(",")]

    # Severity counts
    sev = {}
    for level in ("critical", "major", "minor", "note"):
        v = meta.get(f"findings-{level}", "")
        if v:
            sev[level] = v
    total = meta.get("findings-total", "")

    # Build tag pills
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in tags)

    # Build severity pills (for topbar)
    sev_html = ""
    sev_classes = {"critical": "c", "major": "ma", "minor": "mi", "note": "no"}
    for level, cls in sev_classes.items():
        if level in sev:
            sev_html += f'<span class="pill {cls}">{sev[level]} {level.title()}</span>'

    # Meta line
    meta_parts = []
    if date:
        meta_parts.append(f"<strong>Date</strong> {date}")
    if profile:
        meta_parts.append(f"<strong>Profile</strong> {profile}")
    if groups:
        meta_parts.append(f"<strong>Groups</strong> {' · '.join(groups)}")
    meta_line = '<span class="sep"></span>'.join(
        f'<span class="meta">{p}</span>' for p in meta_parts
    )

    # Source line
    source_clean = re.sub(r"\[\[|\]\]", "", source)
    source_line = f'<span class="meta"><strong>Source</strong> {source_clean}</span>' if source_clean else ""

    # Eyebrow
    doc_type = meta.get("type", "Document")
    eyebrow = doc_type.replace("-", " ").title()

    return {
        "TITLE": title,
        "DATE": date,
        "TAGS_HTML": tag_html,
        "SEV_PILLS": sev_html,
        "META_LINE": meta_line,
        "SOURCE_LINE": source_line,
        "EYEBROW": eyebrow,
        "TOTAL_FINDINGS": total,
    }


# ---------------------------------------------------------------------------
# 5. Pandoc conversion
# ---------------------------------------------------------------------------

def md_to_html_body(md_text: str) -> str:
    """Run pandoc to convert Markdown → HTML fragment."""
    result = subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "html5", "--no-highlight",
         "--wrap=none", "--section-divs"],
        input=md_text, capture_output=True, text=True, check=True,
    )
    return result.stdout


# ---------------------------------------------------------------------------
# 6. Post-process: enhance critique findings into cards (client-side JS)
# ---------------------------------------------------------------------------
# This is handled by a <script> block in the templates — it detects h3 elements
# matching "F-XX:" patterns and wraps them in styled card divs at page load.
# No server-side post-processing needed.


# ---------------------------------------------------------------------------
# 7. Assemble
# ---------------------------------------------------------------------------

def assemble(template_path: Path, placeholders: dict, body_html: str, has_math: bool, theme: str | None = None) -> str:
    """Read template, replace placeholders, inject body."""
    tpl = template_path.read_text(encoding="utf-8")

    # Set initial theme via data-theme attribute on <html>
    if theme:
        tpl = tpl.replace('<html lang="en">', f'<html lang="en" data-theme="{theme}">')

    # Inject body
    tpl = tpl.replace("{{CONTENT}}", body_html)

    # Inject all placeholders
    for key, val in placeholders.items():
        tpl = tpl.replace("{{" + key + "}}", str(val))

    # Math support
    if has_math:
        katex_head = (
            '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/katex.min.css">\n'
            '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/katex.min.js"></script>\n'
            '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/contrib/auto-render.min.js" '
            'onload="renderMathInElement(document.body,{delimiters:[{left:\'$$\',right:\'$$\',display:true},'
            '{left:\'$\',right:\'$\',display:false}]})"></script>'
        )
    else:
        katex_head = ""
    tpl = tpl.replace("{{KATEX}}", katex_head)

    # Theme switcher — inject before </body>
    switcher_path = template_path.parent / "_switcher.html"
    if switcher_path.exists():
        switcher = switcher_path.read_text(encoding="utf-8")
        tpl = tpl.replace("</body>", switcher + "\n</body>")

    return tpl


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Convert Obsidian MD → polished HTML")
    parser.add_argument("input", help="Markdown file path")
    parser.add_argument("output_dir", nargs="?", default=None, help="Output directory (default: same as input)")
    parser.add_argument("--style", choices=["academic", "report", "minimal", "magazine"],
                        default=None, help="Visual style (default: auto-detect)")
    parser.add_argument("--theme", choices=["light", "dark"], default=None,
                        help="Initial color theme (default: template's own default)")
    parser.add_argument("--title", default=None, help="Override document title")
    args = parser.parse_args()

    # Resolve input
    inp = Path(args.input)
    if not inp.exists():
        print(f"Error: File not found: {inp}", file=sys.stderr)
        sys.exit(1)

    md_raw = inp.read_text(encoding="utf-8")
    if not md_raw.strip():
        print("Error: File is empty.", file=sys.stderr)
        sys.exit(1)

    # Step 1: frontmatter
    meta, body = extract_frontmatter(md_raw)

    # Step 2: preprocess
    body, has_math = preprocess(body)

    # Extract title from first H1 if not in metadata
    title = args.title or meta.get("title", "")
    if not title:
        m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        if m:
            title = m.group(1).strip()
        else:
            title = inp.stem

    # Step 3: style
    style = args.style or detect_style(meta, body)

    # Step 4: metadata → HTML fragments
    placeholders = meta_html(meta, style)
    placeholders["TITLE"] = title
    placeholders["FILENAME"] = inp.stem

    # Step 5: pandoc
    body_html = md_to_html_body(body)

    # Step 6: template
    tpl_path = TEMPLATES_DIR / f"{style}.html"
    if not tpl_path.exists():
        print(f"Error: Template not found: {tpl_path}", file=sys.stderr)
        sys.exit(1)

    html = assemble(tpl_path, placeholders, body_html, has_math, theme=args.theme)

    # Step 7: write
    out_dir = Path(args.output_dir) if args.output_dir else inp.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / (inp.stem + ".html")
    out_path.write_text(html, encoding="utf-8")

    # Summary to stdout as JSON for the skill to parse
    print(json.dumps({
        "input": str(inp),
        "output": str(out_path),
        "style": style,
        "title": title,
        "has_math": has_math,
        "words": len(body.split()),
    }))


if __name__ == "__main__":
    main()
