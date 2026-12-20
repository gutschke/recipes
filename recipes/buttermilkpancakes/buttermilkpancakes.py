#!/usr/bin/env python3
"""Light and fluffy buttermilk pancakes -> HTML + one-page PDF.

Output names derive from this script's name (buttermilkpancakes.py ->
buttermilkpancakes.html / .pdf). A photo next to the script with the same stem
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

THEME = "#a0611c"   # griddle brown / maple
TINT = "#fbf5ec"
RULE = "#ead8bf"

TITLE = "Light and Fluffy Buttermilk Pancakes"
SUBTITLE = "Skillet-sized, with whipped egg whites"
META = ["4 large pancakes, a full breakfast for 4", "15 min prep", "about 35 min at the stove"]

# (group, [(name, qty, note)]). Numbers are grams; strings are printed as-is.
INGREDIENTS = [
    ("Dry", [
        ("All-purpose flour", 285, ""),
        ("Baking powder", 4, "1 tsp, double-acting"),
        ("Baking soda", 3, "½ tsp"),
        ("Kosher salt", 3, "1 tsp Diamond, ½ tsp Morton"),
    ]),
    ("Whites", [
        ("Eggs, large, separated", "2", "whites into a clean, grease-free bowl, yolks into the butter"),
        ("Sugar", 12, "1 Tbsp"),
    ]),
    ("Wet", [
        ("Unsalted butter", 55, "4 Tbsp"),
                ("Cream cheese", "–", "only if short on sour cream (table)"),
        ("Sour cream", 230, "1 cup; short? see table"),
        ("Buttermilk", 360, "1½ cups; or powder + water (table)"),
        ("Vanilla extract", 5, "1 tsp"),
    ]),
    ("Griddle and serving", [
        ("Ghee, or butter + a little oil", "–", "for filming the skillet"),
        ("Butter and warm maple syrup", "–", ""),
    ]),
]

# Short on sour cream and/or using buttermilk powder (Saco). Cream cheese tops
# up the missing sour cream. Powder always goes in the dry, water in the wet.
SUBS_HEAD = ["Sour cream", "Cream cheese", "With buttermilk", "With powder only"]
SUBS = [
    ("230 g (1 cup)", "–", "360 g buttermilk", "33 g powder + 330 g water"),
    ("about 150 g (⅔ cup)", "50 g", "390 g buttermilk + 4 g powder",
     "40 g powder + 355 g water"),
    ("about 75 g (⅓ cup)", "90 g", "420 g buttermilk + 8 g powder",
     "46 g powder + 385 g water"),
    ("none", "140 g", "450 g buttermilk + 12 g powder",
     "53 g powder + 410 g water"),
]
SUBS_INTRO = ("Find the row nearest the sour cream you have, and use all of it. "
              "Powder goes in the dry, water in the wet. Use water, not milk.")

STEPS = [
    ("Heat",
     "Oven at 95 °C (200 °F) with a rack on a sheet pan for holding. Heat a "
     "12 in (30 cm) carbon-steel skillet over medium for 4–5 min, until a "
     "drop of water skitters, then turn it to medium-low."),
    ("Dry",
     "In a large bowl on the scale, weigh the flour, baking powder, soda and "
     "salt, plus any buttermilk powder from the table. Whisk well."),
    ("Wet",
     "Melt the butter in a small bowl in the microwave, about 1 min; if using "
     "cream cheese, add it for the last 15 s and whisk smooth. Separate the "
     "yolks straight into the butter and whisk, then whisk in the sour cream, "
     "the buttermilk (or water) and the vanilla."),
    ("Whites",
     "Whip to soft peaks, add the sugar, and whip to firm, glossy peaks that "
     "just bend at the tip. Not dry or grainy."),
    ("Batter",
     "Pour the wet over the dry and fold just until no dry flour remains; "
     "leave lumps. Fold in the whites in one go, until only a few streaks "
     "remain."),
    ("Each pancake",
     "Film the skillet with ghee and wipe out the excess. Pour in a quarter "
     "of the batter (about 265 g) and spread to about 23 cm (9 in), clear of "
     "the pan wall."),
    ("Cook",
     "Cover and cook on medium-low for 3–5 min, until the edges look matte, "
     "the rim is set and the underside is deep golden. Flip with a wide fish "
     "spatula and cook uncovered 2–3 min "
     "more, until the center springs back and reads 93 °C (200 °F). Hold on "
     "the rack in the oven, uncovered. The pan builds heat: turn it down a "
     "notch after the first pancake."),
    ("Serve",
     "Butter and warm maple syrup."),
]

NOTES = [
    ("Other options",
     "Kefir or any cultured buttermilk works 1:1 for the "
     "buttermilk. Crème fraîche or Schmand can replace the sour cream for a "
     "milder tang."),
    ("Pan size",
     "In a 10 in (25 cm) skillet, spread to 18 cm (7 in); the thicker "
     "pancakes take 4–6 min covered and 3–4 min uncovered. For 16 small "
     "pancakes, cook 60 g each on a griddle, about 2 min per side, uncovered."),
    ("Bigger appetites",
     "Make 1.25× with 3 whole eggs, about 330 g per pancake."),
    ("Heat",
     "Batters made with buttermilk powder brown quickly; keep the pan at "
     "medium-low."),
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
.left {{ float: left; width: 35%; background: {tint}; border: 1px solid {rule};
         border-radius: 8px; padding: 0.8em 0.9em; }}
.right {{ margin-left: 38%; margin-bottom: 0.8em; }}
.cols {{ overflow: hidden; margin-bottom: 0.8em; }}
h2 {{ color: {theme}; font-size: 1.12em; margin: 0 0 0.45em; border-bottom: 1px solid {rule};
      padding-bottom: 0.2em; }}
h3 {{ color: {theme}; font-size: 0.8em; font-weight: 700; text-transform: uppercase;
      letter-spacing: 0.05em; margin: 1em 0 0.3em; }}
table.ing {{ width: 100%; border-collapse: collapse; font-size: 0.9em; }}
table.ing td {{ padding: 0.14em 0; vertical-align: top; border-bottom: 1px dotted {rule}; }}
table.ing tr.grp td {{ color: {theme}; font-size: 0.88em; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.05em; padding-top: 0.75em;
    border-bottom: none; }}
table.ing tr.grp:first-child td {{ padding-top: 0; }}
td.q {{ font-weight: 700; white-space: nowrap; text-align: right; width: 3.6em; }}
.inote {{ display: block; color: #6b6b6b; font-size: 0.86em; }}
.subs {{ border: 1px solid {rule}; border-radius: 6px; padding: 0.45em 0.7em 0.5em;
         margin: 0; background: {tint}; clear: both; }}
.subs h3 {{ margin: 0 0 0.2em; }}
.sintro {{ margin: 0 0 0.35em; font-size: 0.86em; }}
.subs table {{ width: 100%; border-collapse: collapse; font-size: 0.84em; }}
.subs th {{ text-align: left; color: {theme}; font-size: 0.92em; padding: 0 0.4em 0.2em 0;
           border-bottom: 1px solid {rule}; }}
.subs td {{ white-space: nowrap; padding: 0.22em 0.4em 0.22em 0; border-bottom: 1px dotted {rule}; vertical-align: top; }}
.subs tr:last-child td {{ border-bottom: none; }}
.photo {{ width: 100%; max-width: 1.9in; display: block; margin: 0 auto 0.7em;
          border-radius: 8px; }}
ol.steps {{ list-style: none; counter-reset: s; margin: 0; padding: 0; }}
ol.steps li {{ counter-increment: s; position: relative; padding-left: 1.9em; margin-bottom: 0.55em;
              font-size: 0.95em; }}
ol.steps li::before {{ content: counter(s); position: absolute; left: 0; top: 0.05em;
    width: 1.35em; height: 1.35em; line-height: 1.35em; border-radius: 50%; background: {theme};
    color: #fff; text-align: center; font-size: 0.85em; font-weight: 700; }}
ol.steps strong.t {{ color: {theme}; }}
.note {{ background: #faf6f0; border-left: 3px solid {theme}; border-radius: 0 6px 6px 0;
         padding: 0.45em 0.7em; margin: 0.55em 0 0; font-size: 0.86em; }}
.note strong {{ color: {theme}; }}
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
    out.append('<table class="ing">')
    for group, items in INGREDIENTS:
        out.append(f'<tr class="grp"><td colspan="2">{html.escape(group)}</td></tr>')
        for name, qty, note in items:
            n = html.escape(name)
            if note:
                n += f'<span class="inote">{html.escape(note)}</span>'
            out.append(f'<tr><td>{n}</td><td class="q">{fmt_qty(qty)}</td></tr>')
    out.append("</table>")
    out.append("</div>")
    out.append('<div class="right"><h2>Method</h2><ol class="steps">')
    for title, body in STEPS:
        out.append(f'<li><strong class="t">{title}.</strong> {body}</li>')
    out.append("</ol>")
    for title, body in NOTES:
        out.append(f'<div class="note"><strong>{title}:</strong> {body}</div>')
    out.append("</div>")
    out.append('<div class="subs"><h3>Short on sour cream? Using buttermilk powder?</h3>')
    out.append(f'<p class="sintro">{html.escape(SUBS_INTRO)}</p><table>')
    out.append("<tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in SUBS_HEAD) + "</tr>")
    for row in SUBS:
        out.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>")
    out.append("</table></div>")
    out.append("</body></html>")
    doc = "\n".join(out)
    head, body = doc.split("</head>", 1)
    # keep numbers with their units
    body = re.sub(r"(\d) (?=°|g\b|min\b|s\b|h\b|lb\b|in\b|cm\b|L\b|tsp\b|Tbsp\b|×)",
                  r"\1&nbsp;", body)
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
