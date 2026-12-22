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
    "title": "Chicken Shawarma Bowls",
    "subtitle": "with saffron rice, yogurt flatbread, toasted chickpeas, charred cauliflower, "
                "tomato-feta salad and sumac onions",
    "meta": ["Serves 4", "About 1 hour 10 minutes", "Broiler + 2 skillets"],
    "photo": None,
    # (group, [(quantity, ingredient)])
    "ingredients": [
        ("Sumac onions", [
            ("200 g", "red onion (1 medium)"),
            ("4 g", "salt (2%)"),
            ("30 g", "lemon juice"),
            ("1 tsp", "sumac"),
            ("10 g", "parsley, chopped"),
        ]),
        ("Yogurt flatbreads (6)", [
            ("250 g", "all-purpose flour (100%)"),
            ("7 g", "baking powder (2.8%)"),
            ("5 g", "salt (2%)"),
            ("200 g", "Greek yogurt (80%)"),
            ("10–30 g", "water, only as needed"),
            ("30 g", "ghee, melted"),
            ("1 clove", "garlic, grated"),
            ("5 g", "parsley, chopped"),
        ]),
        ("Yogurt-dill sauce", [
            ("240 g", "Greek yogurt"),
            ("20 g", "lemon juice"),
            ("1 clove", "garlic, grated"),
            ("10 g", "dill, chopped"),
            ("3 g", "salt; black pepper"),
        ]),
        ("Saffron rice", [
            ("200 g", "long-grain white rice"),
            ("300 g", "water"),
            ("3 g", "salt"),
            ("1 pinch", "saffron (about 20 threads)"),
        ]),
        ("Tomato-feta salad", [
            ("600 g", "cherry tomatoes (2 US pints), halved"),
            ("4 g", "salt"),
            ("30 g", "EVOO"),
            ("15 g", "pomegranate molasses"),
            ("75 g", "feta, crumbled"),
            ("30 g", "brined onions, from above"),
            ("10 g", "mint and parsley, torn"),
        ]),
        ("Charred cauliflower", [
            ("800 g", "cauliflower (1 head), in florets"),
            ("30 g", "EVOO"),
            ("5 g", "salt"),
            ("1 tsp", "cumin, freshly ground"),
            ("40 g", "tahini"),
            ("15 g", "lemon juice"),
            ("30–40 g", "cold water"),
        ]),
        ("Chickpeas & chicken", [
            ("1 can", "chickpeas (15 oz / 425 g), drained"),
            ("45 g", "EVOO, divided"),
            ("½ tsp", "Aleppo pepper"),
            ("454 g", "boneless, skinless chicken thighs (1 lb)"),
            ("6 g", "salt, divided"),
            ("250 g", "zucchini (1 medium), grated"),
            ("40 g", "Swiss chard leaves, minced"),
            ("60 g", "water, to deglaze"),
        ]),
        ("Shawarma spice, freshly ground", [
            ("1 tsp each", "garlic powder, onion powder, paprika"),
            ("½ tsp", "turmeric"),
            ("¼ tsp each", "black pepper, cumin, coriander, cinnamon"),
        ]),
        ("To finish", [
            ("2", "small cucumbers, sliced"),
            ("½", "pomegranate, kernels only"),
            ("10 g", "mint and parsley, torn"),
        ]),
    ],
    # (when, title, text)
    "steps": [
        ("T−70", "Brine the onions.",
         "Shave paper-thin on the mandoline and toss with the salt. After 10 min, once limp, "
         "add lemon juice and sumac. Set aside 30 g for the tomato salad. Fold the parsley into the rest only at serving so it stays green."),
        ("T−65", "Mix the dough.",
         "Tare a bowl; whisk flour, baking powder and salt, then work in the yogurt. Add water only "
         "if dry flour remains. Knead 1 min until smooth and just tacky. Cover; rest at least 20 min."),
        ("T−55", "Drain the zucchini; make the sauces.",
         "Toss the zucchini with 2 g of the salt and leave in a sieve. Whisk the yogurt-dill sauce and chill. "
         "Whisk tahini with lemon juice until it seizes, then thin with cold water until pourable; "
         "salt to taste."),
        ("T−48", "Chop the chicken.",
         "Trim the thighs and chop finely with a chef's knife. Aim for a coarse, uneven grind. "
         "Keep cold until needed."),
        ("T−40", "Start the rice.",
         "Crumble the saffron into a spoonful of the water, hot, and steep while rinsing the rice. "
         "Simmer covered with the saffron, remaining water and salt for 12–15 min. Rest off the heat, lid on, "
         "for at least 10 min."),
        ("T−38", "Toast the chickpeas.",
         "Pat very dry. Set two-thirds aside for the chicken. Fry the rest in 30 g EVOO in a large "
         "stainless or carbon-steel skillet over medium-high, 6–8 min, until deep gold and "
         "rattling. Lift out, leaving the oil behind; season with the Aleppo pepper and a pinch of salt. "
         "Keep uncovered so they stay crisp."),
        ("T−30", "Char the cauliflower.",
         "Toss the dry florets with EVOO, salt and cumin. Broil on high in one uncrowded layer on a "
         "bare metal sheet, about 15 cm (6 in) from the heat, 12–16 min, turning once. First check at 8 min. "
         "Look for black edges and stems that are just tender."),
        ("T−28", "Brown the chicken hard.",
         "Add the last 15 g EVOO to the chickpea skillet over high heat. Press in the chicken as one even layer, "
         "season with 4 g salt, and leave it alone for 4–5 min until well browned underneath. "
         "Flip in pieces, break up, and cook through: 74°C (165°F), no pink."),
        ("T−20", "Bloom the spices, then add the vegetables.",
         "Drop to medium. Push the meat aside and stir the spice mix into the fat for 30 seconds, "
         "adding a little oil if the pan is dry; garlic powder scorches fast. "
         "Deglaze at once with the water. Squeeze the zucchini dry in a towel, add with the chard, and cook "
         "3–4 min until no liquid pools. Fold in the reserved chickpeas, taste for salt, cover and "
         "hold on low."),
        ("T−18", "Salt the tomatoes.",
         "Toss with the salt and leave 15 min. Dress in their own juices with EVOO, pomegranate molasses, "
         "reserved onions and herbs just before serving; fold in the feta last."),
        ("T−15", "Cook the flatbreads.",
         "Divide into 6 (about 75 g each) and roll 2–3 mm thick. Cook in dry, very hot cast iron, "
         "60–90 seconds per side, until blistered and puffed. Brush with the ghee, garlic and parsley; "
         "stack in a towel to keep them soft."),
        ("T", "Assemble.",
         "Rice, chicken, cucumber and yogurt-dill sauce, then scatter with mint, parsley, pomegranate kernels "
         "and, last, the toasted chickpeas. "
         "Drizzle the tahini over the cauliflower. Serve it, the onions, tomato salad and flatbreads alongside."),
    ],
    "notes": [
        ("Make ahead",
         "Onions (without parsley), both sauces and the spice mix keep 1 day chilled. The chicken reheats well; "
         "loosen with a splash of water. Chickpeas, tomatoes and flatbreads are best fresh."),
        ("Other options",
         "Chicken thighs: ground chicken. Pomegranate molasses: 10 g lemon juice + 5 g honey. Aleppo pepper: pul biber or gochugaru. "
         "Mint: more parsley or dill."),
    ],
}

CSS = """
@page { size: Letter; margin: 0.45in 0.5in; }
* { box-sizing: border-box; }
html { font-size: %(size)spt; }
body { margin: 0 auto; max-width: 7.5in; color: #2b2622; line-height: 1.32;
       font-family: "Source Sans 3", "Source Sans Pro", "Noto Sans", "DejaVu Sans", Arial, sans-serif; }
header { text-align: center; border-bottom: 2px solid #a8501f; padding-bottom: .45em; margin-bottom: .7em; }
h1 { margin: 0; font: bold 2.1em/1.15 Georgia, "Noto Serif", "DejaVu Serif", serif; color: #a8501f; }
.sub { font-style: italic; margin: .2em 0; }
.meta { font-size: .92em; color: #6b5d52; }
.cols { display: table; width: 100%%; table-layout: fixed; }
.ing, .method { display: table-cell; vertical-align: top; }
.ing { width: 35%%; background: #fbf1e6; padding: .6em .8em; border-radius: 6px; }
.method { padding-left: 1.1em; }
.ing h2 { font-size: .86em; letter-spacing: .06em; text-transform: uppercase; color: #a8501f;
          margin: .65em 0 .15em; }
.ing h2.first { margin-top: 0; }
.ing ul { list-style: none; margin: 0; padding: 0; }
.ing li { padding-left: .8em; text-indent: -.8em; line-height: 1.25; }
.photo { display: block; width: 1.8in; margin: 0 auto .6em; border-radius: 8px; }
.step { margin: 0 0 .5em; }
.when { font-size: .82em; font-weight: bold; color: #fff; background: #a8501f; border-radius: 3px;
        padding: .05em .4em; margin-right: .35em; white-space: nowrap; }
.key { font-size: .9em; color: #6b5d52; margin: 0 0 .5em; }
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
    steps = "".join(f'<p class="step"><span class="when">{e(w)}</span><b>{e(t)}</b> {e(x)}</p>'
                    for w, t, x in r["steps"])
    notes = "".join(f'<div class="note"><b>{e(t)}.</b> {e(x)}</div>' for t, x in r["notes"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(r["title"])}</title><style>{CSS % {"size": size}}</style></head><body>
<header><h1>{e(r["title"])}</h1><div class="sub">{e(r["subtitle"])}</div>
<div class="meta">{" · ".join(map(e, r["meta"]))}</div></header>
<div class="cols"><div class="ing">{ing}</div><div class="method">
<p class="key">Times are minutes before serving (T).</p>{steps}{notes}</div></div></body></html>"""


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
