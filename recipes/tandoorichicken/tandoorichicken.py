#!/usr/bin/env python3
"""Builds <stem>.html and <stem>.pdf from the recipe data below.

Photo: put <stem>.jpg/.jpeg/.png/.webp next to this script, or set
RECIPE["photo"], and it appears at the top of the ingredient panel.
"""
import re
import shutil
import subprocess
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEM = Path(__file__).stem

RECIPE = {
    "title": "Smoky Tandoori-Style Chicken Thighs",
    "subtitle": "with black garlic, Chinese black cardamom and smoked paprika",
    "meta": ["Serves 4", "35 minutes active", "45 minutes to 8 hours marinating"],
    "photo": None,
    # (group, [(quantity, ingredient)])
    "ingredients": [
        ("Spice paste", [
            ("4 g", "cumin seeds (2 tsp)"),
            ("3 g", "coriander seeds (1½ tsp)"),
            ("1.5 g", "black peppercorns (½ tsp)"),
            ("2", "cloves"),
            ("½ pod", "Chinese black cardamom (cao guo), seeds only"),
            ("0.3 g", "decorticated green cardamom seeds (⅛ tsp, or 2 pods)"),
            ("10 g", "kosher salt (1.25% of the chicken)"),
            ("15 g", "black garlic (3–4 cloves), thinly sliced"),
        ]),
        ("Marinade", [
            ("10 g", "fresh garlic (2 cloves), grated"),
            ("15 g", "fresh ginger, finely grated"),
            ("10 g", "smoked paprika, sweet or hot (1½ tbsp)"),
            ("3 g", "Kashmiri chili powder (1 tsp)"),
            ("1.5 g", "turmeric (½ tsp)"),
            ("1 g", "kasuri methi (dried fenugreek leaves), crumbled"),
            ("1.5 g", "liquid smoke (¼ tsp)"),
            ("15 g", "lemon juice"),
            ("15 g", "EVOO"),
            ("100 g", "Greek yogurt"),
        ]),
        ("Chicken", [
            ("800 g", "boneless, skin-on chicken thighs (1¾ lb, about 6)"),
            ("15 g", "ghee, melted"),
        ]),
        ("To finish", [
            ("1", "lemon, in wedges"),
            ("10 g", "cilantro, chopped"),
        ]),
    ],
    # (title, text)
    "steps": [
        ("Toast and grind.",
         "In a dry skillet over medium heat, toast the cumin, coriander, peppercorns and cloves for "
         "1–2 min. Add both kinds of cardamom seeds for the last 30 seconds. Stop when the cumin is fragrant and a "
         "shade darker. Tip out at once and let cool. Grind in an electric spice grinder with the salt and the sliced black garlic, "
         "pulsing and scraping down, until no lumps remain. The salt and dry spices keep the sticky garlic from clumping."),
        ("Mix the marinade.",
         "In a bowl large enough for the chicken, whisk the ground spice mix with all the "
         "marinade ingredients. Taste now, before any raw chicken goes in: it should be bold and a little too salty."),
        ("Score and marinate.",
         "Pat the thighs dry. Score through the skin at 2 cm (¾ in) intervals, and cut 2–3 shallow slashes in the "
         "thick parts of the meat side. Rub the marinade into the meat side and all the cuts. "
         "Leave 45 min at room temperature, or 2–8 hours chilled. "
         "Don't go longer: the raw ginger turns the surface mushy."),
        ("Set up the grill.",
         "Heat one side to medium-high, about 230°C (450°F), and leave the other side off. Clean and oil the grates. "
         "Wipe the skin nearly clean, so it renders and browns before the marinade burns. Leave a thin, even coat on the meat side."),
        ("Cook over indirect heat.",
         "Lay the thighs skin side up on the cool side, cover, and cook to 72–74°C (162–165°F) in the thickest "
         "part, about 15–20 min. First check at 12 min. Much of the fat renders here, away from the flames."),
        ("Baste and char.",
         "Brush with the ghee and move over direct heat, skin side down, 2–3 min, then turn for 1–2 min. "
         "Look for blackened spots and 80–85°C (175–185°F), where the connective tissue softens. "
         "Stay close: skin and ghee flare up, and black garlic and paprika go from charred to bitter fast. "
         "Move back to the cool side if flames catch."),
        ("Rest and serve.",
         "Rest 5 min, skin side up. Finish with cilantro and lemon wedges. Serve with naan or rice."),
    ],
    "notes": [
        ("Oven",
         "Wipe the skin as above, then roast skin side up on a rack over a foil-lined sheet pan at 220°C (425°F) to 72–74°C (162–165°F), about "
         "18–22 min, first check at 15 min. Brush with the ghee and broil on high, about 15 cm (6 in) from the heat, "
         "2–4 min, until charred in spots and 80–85°C (175–185°F)."),
        ("Chicken",
         "Debone about 1.1 kg (2½ lb) bone-in thighs, keeping the skin attached; save the bones for stock. Skinless "
         "thighs also work and cook a few minutes faster."),
        ("Make ahead",
         "The toasted spices, ground without salt and black garlic, keep for weeks in a sealed jar. The marinade, without chicken, keeps 2 days chilled."),
        ("Other options",
         "Cao guo: 1 pod Indian black cardamom. Kashmiri chili: 1.5 g cayenne, or 3 g gochugaru. "
         "Kasuri methi: 0.5–1 g fenugreek seeds, toasted and ground with the other spices. "
         "Black garlic: roasted garlic plus 5 g dark miso, whisked into the marinade instead of ground. Liquid smoke: leave it out over charcoal or wood."),
    ],
}

CSS = """
@page { size: Letter; margin: 0.45in 0.5in; }
* { box-sizing: border-box; }
html { font-size: %(size)spt; }
body { margin: 0 auto; max-width: 7.5in; color: #2b2622; line-height: 1.32;
       font-family: "Source Sans 3", "Source Sans Pro", "Noto Sans", "DejaVu Sans", Arial, sans-serif; }
header { text-align: center; border-bottom: 2px solid #a8321f; padding-bottom: .45em; margin-bottom: .7em; }
h1 { margin: 0; font: bold 2.1em/1.15 Georgia, "Noto Serif", "DejaVu Serif", serif; color: #a8321f; }
.sub { font-style: italic; margin: .2em 0; }
.meta { font-size: .92em; color: #6b5d52; }
.cols { display: table; width: 100%%; table-layout: fixed; }
.ing, .method { display: table-cell; vertical-align: top; }
.ing { width: 35%%; background: #fbf1e6; padding: .6em .8em; border-radius: 6px; }
.method { padding-left: 1.1em; }
.ing h2 { font-size: .86em; letter-spacing: .06em; text-transform: uppercase; color: #a8321f;
          margin: .65em 0 .15em; }
.ing h2.first { margin-top: 0; }
.ing ul { list-style: none; margin: 0; padding: 0; }
.ing li { padding-left: .8em; text-indent: -.8em; line-height: 1.25; }
.photo { display: block; width: 1.8in; margin: 0 auto .6em; border-radius: 8px; }
.step { margin: 0 0 .5em; }
.num { font-size: .82em; font-weight: bold; color: #fff; background: #a8321f; border-radius: 3px;
       padding: .05em .45em; margin-right: .35em; white-space: nowrap; }
.note { border-left: 4px solid #6f7f3a; background: #f3f5ea; padding: .35em .7em; margin: .55em 0 0; font-size: .95em; }
"""


def find_photo():
    if RECIPE["photo"]:
        return RECIPE["photo"]
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        if (HERE / (STEM + ext)).exists():
            return STEM + ext
    return None


def render_html(size):
    r, e = RECIPE, escape
    photo = find_photo()
    ing = f'<img class="photo" src="{e(photo)}" alt="{e(r["title"])}">' if photo else ""
    for i, (group, items) in enumerate(r["ingredients"]):
        ing += f'<h2{" class=first" if i == 0 else ""}>{e(group)}</h2><ul>'
        ing += "".join(f"<li>{f'<b>{e(q)}</b> ' if q else ''}{e(t)}</li>" for q, t in items) + "</ul>"
    steps = "".join(f'<p class="step"><span class="num">{n}</span><b>{e(t)}</b> {e(x)}</p>'
                    for n, (t, x) in enumerate(r["steps"], 1))
    notes = "".join(f'<div class="note"><b>{e(t)}.</b> {e(x)}</div>' for t, x in r["notes"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(r["title"])}</title><style>{CSS % {"size": size}}</style></head><body>
<header><h1>{e(r["title"])}</h1><div class="sub">{e(r["subtitle"])}</div>
<div class="meta">{" · ".join(map(e, r["meta"]))}</div></header>
<div class="cols"><div class="ing">{ing}</div><div class="method">{steps}{notes}</div></div></body></html>"""


def make_pdf(html, pdf):
    """Write the PDF and return its page count."""
    try:
        from weasyprint import HTML
    except ImportError:
        chrome = next((c for c in ("google-chrome", "chromium", "chromium-browser", "chrome")
                       if shutil.which(c)), None)
        if not chrome:
            raise SystemExit("Install WeasyPrint or Chrome to build the PDF.")
        subprocess.run([chrome, "--headless", "--no-sandbox", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
        return len(re.findall(rb"/Type\s*/Page\b", pdf.read_bytes()))
    doc = HTML(filename=str(html)).render()
    doc.write_pdf(str(pdf))
    return len(doc.pages)


def main():
    html, pdf = HERE / f"{STEM}.html", HERE / f"{STEM}.pdf"
    size = 11.0
    while True:
        html.write_text(render_html(size), encoding="utf-8")
        pages = make_pdf(html, pdf)
        if pages == 1 or size <= 7.5:
            break
        size -= 0.25
    print(f"{pdf.name}: {pages} page(s) at {size}pt")


if __name__ == "__main__":
    main()
