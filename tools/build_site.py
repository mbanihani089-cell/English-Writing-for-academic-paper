"""Build docs/index.html (the prompt builder) from the Markdown prompt files.

Run from the repository root after editing any file in prompts/ or fields/:

    python tools/build_site.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK = re.compile(r"```text\n(.*?)```", re.S)


def blocks(text):
    return [b.rstrip("\n") for b in BLOCK.findall(text)]


def headed_blocks(text, level="## "):
    """Return (heading, first text block) pairs for each heading of the given level."""
    out = []
    parts = re.split(r"^" + re.escape(level), text, flags=re.M)[1:]
    for part in parts:
        heading = part.splitlines()[0].strip()
        found = blocks(part)
        if found:
            out.append((heading, found[0]))
    return out


def main():
    main_md = (ROOT / "prompts/01-full-evaluation-prompt.md").read_text(encoding="utf-8")
    full, short = blocks(main_md)[:2]

    sections = [{"name": h, "block": b} for h, b in
                headed_blocks((ROOT / "prompts/03-section-prompts.md").read_text(encoding="utf-8"))]

    followups = []
    for h, b in headed_blocks((ROOT / "prompts/02-follow-up-prompts.md").read_text(encoding="utf-8")):
        followups.append({"name": re.sub(r"^\d+\.\s*", "", h), "block": b})

    fields = []
    for f in sorted((ROOT / "fields").glob("[0-9][0-9]-*.md")):
        text = f.read_text(encoding="utf-8")
        lines = text.splitlines()
        title = lines[0].lstrip("# ").strip()
        covers = lines[2].strip() if len(lines) > 2 else ""
        fields.append({"name": title, "covers": covers, "block": blocks(text)[0]})

    data = {"full": full, "short": short, "sections": sections,
            "followups": followups, "fields": fields}

    template = (ROOT / "tools/site_template.html").read_text(encoding="utf-8")
    html = template.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    out = ROOT / "docs/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}: {len(fields)} fields, "
          f"{len(sections)} sections, {len(followups)} follow-ups")


if __name__ == "__main__":
    main()
