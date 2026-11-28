#!/usr/bin/env python3
"""Savory leek bread pudding -> HTML + one-page PDF, for two dish sizes.

Output names derive from this script's name (leekbreadpudding.py ->
leekbreadpudding.html / .pdf). A photo next to the script with the same stem
(.jpg, .jpeg, .png, .webp) is added as a thumbnail.

PDF: WeasyPrint if importable, else headless Chrome/Chromium. The base font is
lowered in 0.25pt steps from 11pt until the PDF is a single page.
"""

import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve()
STEM = SCRIPT.stem
OUT_HTML = SCRIPT.with_name(f"{STEM}.html")
OUT_PDF = SCRIPT.with_name(f"{STEM}.pdf")
PHOTO = None  # optional explicit file name

THEME = "#4f6b2a"   # leek green
TINT = "#f3f6ec"
RULE = "#d5dfc3"

TITLE = "Savory Leek Bread Pudding"
SUBTITLE = "Rosemary focaccia, melted leeks and Jarlsberg or Gruyère"
META = ["Serves 8–10 (9 × 12 in) or 5–6 (8 × 8 in)",
        "About 2¼ h, 45 min of it active"]
SIZES = ["9 × 12 in", "8 × 8 in"]

# (name, [qty per size], note). Numbers are grams; strings are printed as-is.
INGREDIENTS = [
    ("Bread", [
        ("Rosemary focaccia", [450, 270], "2.5 cm (1 in) cubes; part of a loaf"),
    ]),
    ("Melted leeks", [
        ("Leeks, white and light green", [300, 180], "1 cm (½ in) rounds; 3–4 leeks"),
        ("Kosher salt", [2, 1], ""),
        ("Butter", [30, 20], ""),
        ("Olive oil", [25, 15], ""),
    ]),
    ("Custard", [
        ("Eggs", [200, 120], "4 large / 2 large + 1 yolk"),
        ("Milk", [1200, 720], ""),
        ("Heavy cream", [240, 150], ""),
        ("Dijon mustard", [5, 3], ""),
        ("Salt", [3, 2], ""),
        ("White pepper", [1, 0.5], ""),
        ("Chives or green onion, minced", [3, 2], ""),
        ("Fresh thyme leaves", [3, 2], ""),
        ("Nutmeg, freshly grated", [1, 0.5], ""),
        ("Jarlsberg or Gruyère, grated", [225, 135], ""),
    ]),
    ("Dish", [
        ("Butter, for greasing", ["–", "–"], ""),
    ]),
]

STEPS = [
    ("Toast the bread",
     "Preheat the oven to 175 °C (350 °F). Spread the focaccia cubes on a sheet "
     "pan, give them a light spray of oil if you like, and toast for about "
     "20 min, turning once, until golden and dry."),
    ("Melt the leeks",
     "Rinse the sliced leeks well in the sink to get the grit out, and drain. "
     "Put them in a dry skillet over medium-high heat, salt them and stir for 5 min. Once they start to soften, "
     "turn the heat to medium-low, add the butter and oil, and cover. Cook for "
     "20–30 min, stirring every 10 min, until very soft."),
    ("Custard",
     "Set a large bowl on the scale and whisk in the eggs, milk, cream, "
     "mustard, salt, pepper, chives, thyme and nutmeg. Stir in the cheese."),
    ("Assemble",
     "Tip the leeks onto the toasted bread on the sheet pan and toss. Butter "
     "the dish and spread the bread and leeks in it. Stir the custard well and "
     "pour it over the bread in one go, moving around the dish so the cheese "
     "ends up evenly spread. Press the bread down so it soaks, leaving a few "
     "cubes sticking out."),
    ("Bake",
     "Bake in the middle of the oven until puffed, browned and set in the "
     "center: about 1½ h for 9 × 12 in, or 60–75 min for 8 × 8 in. Start "
     "checking at 60 min (45 min for the smaller dish). The center should read "
     "about 80 °C (175 °F). If the top browns too early, cover loosely with "
     "foil. Let it rest for 10 min before serving."),
]

NOTES = [
    ("Cheese",
     "Jarlsberg, Gruyère, Comté and Emmentaler all work."),
    ("Make ahead",
     "Assemble, cover and refrigerate overnight. Bake straight from the "
     "fridge and allow about 15 min more."),
    ("Leftovers",
     "Keep for up to 4 days in the fridge. Reheat at 175 °C (350 °F) or in "
     "the microwave."),
]


def find_photo():
    if PHOTO:
        p = SCRIPT.with_name(PHOTO)
        return p if p.exists() else None
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        p = SCRIPT.with_name(STEM + ext)
        if p.exists():
            return p
    return None


def fmt_qty(q):
    if isinstance(q, (int, float)):
        return f"{q:g} g"
    return html.escape(q)


CSS = """
@page {{ size: letter; margin: 0.5in; }}
* {{ box-sizing: border-box; }}
body {{ font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
       font-size: {fs}pt; line-height: 1.36; color: #222; margin: 0; }}
header {{ text-align: center; border-bottom: 2px solid {theme}; padding-bottom: 0.45em;
          margin-bottom: 0.9em; }}
h1 {{ color: {theme}; font-size: 1.75em; margin: 0 0 0.1em; letter-spacing: -0.01em; }}
.subtitle {{ color: #555; font-size: 1em; margin: 0 0 0.2em; font-style: italic; }}
.meta {{ color: #444; font-size: 0.86em; margin: 0; }}
.meta span + span::before {{ content: " • "; color: {theme}; }}
.left {{ float: left; width: 42%; background: {tint}; border: 1px solid {rule};
         border-radius: 8px; padding: 0.8em 0.9em; }}
.right {{ margin-left: 45%; }}
h2 {{ color: {theme}; font-size: 1.12em; margin: 0 0 0.45em; border-bottom: 1px solid {rule};
      padding-bottom: 0.2em; }}
table.ing {{ width: 100%; border-collapse: collapse; font-size: 0.9em; }}
table.ing th {{ color: {theme}; font-size: 0.85em; text-align: right; font-weight: 700;
               padding: 0 0 0.2em; white-space: nowrap; }}
table.ing td {{ padding: 0.14em 0; vertical-align: top; border-bottom: 1px dotted {rule}; }}
table.ing tr.grp td {{ color: {theme}; font-size: 0.88em; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.05em; padding-top: 0.75em;
    border-bottom: none; }}
td.q {{ font-weight: 700; white-space: nowrap; text-align: right; width: 5.2em; }}
td.q.alt {{ font-weight: 600; color: #555; }}
.inote {{ display: block; color: #6b6b6b; font-size: 0.86em; }}
.photo {{ width: 100%; max-width: 1.9in; display: block; margin: 0 auto 0.7em;
          border-radius: 8px; }}
ol.steps {{ list-style: none; counter-reset: s; margin: 0; padding: 0; }}
ol.steps li {{ counter-increment: s; position: relative; padding-left: 1.9em; margin-bottom: 0.55em;
              font-size: 0.95em; }}
ol.steps li::before {{ content: counter(s); position: absolute; left: 0; top: 0.05em;
    width: 1.35em; height: 1.35em; line-height: 1.35em; border-radius: 50%; background: {theme};
    color: #fff; text-align: center; font-size: 0.85em; font-weight: 700; }}
ol.steps strong.t {{ color: {theme}; }}
.note {{ background: #f6f7f2; border-left: 3px solid {theme}; border-radius: 0 6px 6px 0;
         padding: 0.45em 0.7em; margin: 0.55em 0 0; font-size: 0.86em; }}
.note strong {{ color: {theme}; }}
.source {{ margin-top: 0.9em; font-size: 0.75em; color: #777; text-align: center; }}
"""


def render_html(fs, photo):
    out = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">',
           f"<title>{html.escape(TITLE)}</title><style>",
           CSS.format(fs=fs, theme=THEME, tint=TINT, rule=RULE),
           "</style></head><body>",
           f"<header><h1>{html.escape(TITLE)}</h1>",
           f'<p class="subtitle">{html.escape(SUBTITLE)}</p>',
           '<p class="meta">' + "".join(f"<span>{html.escape(m)}</span>" for m in META)
           + "</p></header>",
           '<div class="left">']
    if photo:
        out.append(f'<img class="photo" src="{html.escape(photo.name)}" alt="">')
    out.append("<h2>Ingredients</h2>")
    out.append('<table class="ing"><tr><th></th>'
               + "".join(f"<th>{html.escape(s)}</th>" for s in SIZES) + "</tr>")
    for group, items in INGREDIENTS:
        out.append(f'<tr class="grp"><td colspan="{1 + len(SIZES)}">'
                   f"{html.escape(group)}</td></tr>")
        for name, qtys, note in items:
            n = html.escape(name)
            if note:
                n += f'<span class="inote">{html.escape(note)}</span>'
            cells = "".join(
                f'<td class="q{" alt" if i else ""}">{fmt_qty(q)}</td>'
                for i, q in enumerate(qtys))
            out.append(f"<tr><td>{n}</td>{cells}</tr>")
    out.append("</table></div>")
    out.append('<div class="right"><h2>Method</h2><ol class="steps">')
    for title, body in STEPS:
        out.append(f'<li><strong class="t">{title}.</strong> {body}</li>')
    out.append("</ol>")
    for title, body in NOTES:
        out.append(f'<div class="note"><strong>{title}:</strong> {body}</div>')
    out.append("</div></body></html>")
    doc = "\n".join(out)
    head, body = doc.split("</head>", 1)
    # keep numbers with their units
    body = re.sub(r"(\d) (?=°|g\b|min\b|s\b|h\b|lb\b|in\b|cm\b|×)", r"\1&nbsp;", body)
    body = re.sub(r"× (?=\d)", "×&nbsp;", body)
    return head + "</head>" + body


def pdf_weasyprint(doc_html):
    import weasyprint
    doc = weasyprint.HTML(string=doc_html, base_url=str(SCRIPT.parent)).render()
    return len(doc.pages), doc.write_pdf()


def find_chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    return None


def pdf_chrome(doc_html, chrome):
    with tempfile.TemporaryDirectory() as tmp:
        src = SCRIPT.parent / f".{STEM}.tmp.html"  # same dir so the photo resolves
        dst = Path(tmp) / "out.pdf"
        src.write_text(doc_html, encoding="utf-8")
        try:
            subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                            "--no-pdf-header-footer", f"--print-to-pdf={dst}",
                            src.as_uri()], check=True, capture_output=True)
        finally:
            src.unlink(missing_ok=True)
        data = dst.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page(?!s)", data))
    return pages, data


def main():
    photo = find_photo()
    try:
        import weasyprint  # noqa: F401
        backend = pdf_weasyprint
    except ImportError:
        chrome = find_chrome()
        if not chrome:
            sys.exit("Neither WeasyPrint nor Chrome/Chromium is available.")
        backend = lambda h: pdf_chrome(h, chrome)  # noqa: E731

    fs = 11.0
    while True:
        doc_html = render_html(fs, photo)
        pages, pdf = backend(doc_html)
        if pages == 1 or fs <= 7.5:
            break
        fs -= 0.25
    OUT_HTML.write_text(doc_html, encoding="utf-8")
    OUT_PDF.write_bytes(pdf)
    print(f"{OUT_PDF.name}: {pages} page(s) at {fs:.2f}pt"
          + (f", photo {photo.name}" if photo else ""))
    if pages != 1:
        print("WARNING: did not fit on one page", file=sys.stderr)


if __name__ == "__main__":
    main()
