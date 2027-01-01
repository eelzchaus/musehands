#!/usr/bin/env python3
"""Render the MuseHands tutorial (README.md) to musehands-tutorial.pdf.

Used both locally and by the GitHub Action in .github/workflows/pdf.yml,
so the PDF in the repo always matches the README.

Usage: python3 tools/render_pdf.py [README.md] [musehands-tutorial.pdf]
Deps:  pip install weasyprint markdown pillow
"""
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

CSS = """
@page {
  size: Letter;
  margin: 18mm 16mm 20mm 16mm;
  @bottom-left {
    content: "Give your Muse Hands";
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8pt;
    color: #6b7a6b;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8pt;
    color: #6b7a6b;
  }
}
body {
  font-family: "DejaVu Sans", "Helvetica Neue", Arial, sans-serif;
  font-size: 10.5pt;
  line-height: 1.55;
  color: #1c2420;
}
h1 {
  text-align: center;
  font-size: 26pt;
  margin: 0 0 6pt 0;
  color: #14532d;
}
h2 {
  font-size: 15pt;
  margin: 22pt 0 8pt 0;
  padding-bottom: 4pt;
  border-bottom: 2px solid #bbd6c0;
  color: #14532d;
  page-break-after: avoid;
}
h3 {
  font-size: 12pt;
  margin: 16pt 0 6pt 0;
  color: #1b6a3a;
  page-break-after: avoid;
}
p, li { orphans: 3; widows: 3; }
img { max-width: 100%; }
p > img:only-child, img[width="360"] {
  display: block;
  margin: 6pt auto 12pt auto;
}
a { color: #1b6a3a; text-decoration: none; }
code {
  font-family: "DejaVu Sans Mono", monospace;
  font-size: 9pt;
  background: #eef4ee;
  padding: 1pt 3pt;
  border-radius: 3pt;
}
pre {
  background: #123524;
  color: #e8f5e9;
  padding: 10pt 12pt;
  border-radius: 6pt;
  page-break-inside: avoid;
}
pre code { background: transparent; color: inherit; padding: 0; }
blockquote {
  margin: 10pt 0;
  padding: 6pt 14pt;
  border-left: 4px solid #57a773;
  background: #f2f7f2;
  color: #2c3a30;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 10pt 0;
  font-size: 9.5pt;
}
th, td {
  border: 1px solid #c9d8cb;
  padding: 6pt 8pt;
  vertical-align: top;
  text-align: left;
}
th { background: #e3efe4; color: #14532d; }
tr { page-break-inside: avoid; }
"""


def main() -> int:
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "musehands-tutorial.pdf")
    text = src.read_text(encoding="utf-8")
    body = markdown.markdown(
        text, extensions=["tables", "fenced_code", "sane_lists"]
    )
    html = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<title>Give your Muse Hands</title>"
        f"<style>{CSS}</style></head><body>{body}</body></html>"
    )
    # base_url = folder holding README.md, so relative image paths resolve.
    HTML(string=html, base_url=str(src.resolve().parent)).write_pdf(str(out))
    print(f"Wrote {out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
