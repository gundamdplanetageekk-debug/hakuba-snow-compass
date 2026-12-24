#!/usr/bin/env python3
"""Build guides/index.html (the guides hub) and keep every guide's
breadcrumb data and "More guides" footer consistent.

Add a new guide to CATALOG, then run:  python3 scripts/build_guides_hub.py
Safe to run repeatedly. build_opening_page.py imports breadcrumb_ld() and
related_p() so the generated opening-dates page keeps the same markup.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://hakubacompass.com"

# slug, short title, category, one-line blurb (plain, no prices or dates that go stale)
CATALOG = [
    ("hakuba-opening-dates", "When do Hakuba resorts open? 2026-27 dates", "Plan your season", "Opening and closing dates for all 10 resorts, with live open/closed status."),
    ("hakuba-no-snow", "When Hakuba is short of snow", "Plan your season", "Which resorts still run, keep or cancel, and where else to go."),
    ("hakuba-in-december", "Hakuba in December", "Plan your season", "What early-season skiing is like: openings, snow, crowds."),
    ("hakuba-new-year", "New Year's Eve in Hakuba: fireworks times", "Plan your season", "Where the countdown is, who has early fireworks, and how to get home."),
    ("hakuba-in-january-and-february", "Hakuba in January and February", "Plan your season", "Average snow and temperatures, busy weeks, fireworks and festival dates."),
    ("hakuba-ski-season-end", "When the ski season ends: 2027 dates", "Plan your season", "Closing dates, how early resorts closed last spring, and skiing in March, at Easter and in April."),
    ("hakuba-lift-pass-prices", "Lift pass prices 2026-27", "Plan your season", "Valley Ticket vs single-resort tickets, from the official sites."),
    ("hakuba-wind-lift-closures", "Wind closures and your ticket", "Plan your season", "What happens when lifts close in the wind and where to check."),
    ("hakuba-night-skiing", "Night skiing", "Plan your season", "Which resorts run evening skiing and when."),
    ("best-hakuba-resort-by-conditions", "Which resort today?", "Plan your season", "Best picks for powder, wind, bluebird and family days."),
    ("where-does-hakuba-get-the-most-snow", "Where Hakuba gets the most snow", "Plan your season", "North vs central vs south, plus this week's forecast."),
    ("tokyo-to-hakuba", "Tokyo, Narita and Haneda to Hakuba", "Getting there and around", "Every route compared: train and bus, direct buses and more."),
    ("tokyo-and-hakuba-itinerary", "Tokyo and Hakuba itinerary", "Getting there and around", "7 and 10-day plans, ski first or last, and what to do with bags."),
    ("getting-to-hakuba-and-staying-connected", "Arriving in Hakuba", "Getting there and around", "Bus from Nagano Station, Wi-Fi, eSIM and arrival-day essentials."),
    ("hakuba-shuttle-bus", "Shuttle buses, taxis and driving", "Getting there and around", "How the five bus systems work and how to ride them."),
    ("where-to-stay-in-hakuba", "Where to stay", "Stay and gear", "Area-by-area guide from Echoland to Iwatake."),
    ("hakuba-ski-snowboard-rental", "Ski and snowboard rental", "Stay and gear", "Rent or bring, what to book, fit and powder-day swaps."),
    ("hakuba-with-kids", "Hakuba with kids", "Families", "Child lift tickets, daycare, kids' areas and lessons."),
    ("where-to-eat-in-hakuba", "Hakuba restaurants by area", "Food", "Area-by-area food guide and dinner booking tips."),
    ("what-to-eat-in-hakuba-and-nagano", "What to eat in Hakuba and Nagano", "Food", "Soba, oyaki, local sake and how to order at an izakaya."),
    ("dietary-restrictions-in-hakuba-japan", "Vegetarian, halal, gluten-free and allergies", "Food", "Hidden ingredients and phrases to show staff."),
    ("hakuba-onsen-guide", "Hakuba onsen guide", "Off the slopes", "Public and private baths in Happo, with winter rules."),
    ("hakuba-rest-day", "Rest day ideas", "Off the slopes", "Eight things to do when you need a break from skiing."),
    ("snow-monkey-day-trip-from-hakuba", "Snow monkey day trip", "Off the slopes", "Tours vs DIY by bus, travel times and tips."),
]
TITLES = {s: t for s, t, _, _ in CATALOG}
CATS = []
for _, _, c, _ in CATALOG:
    if c not in CATS:
        CATS.append(c)


def breadcrumb_ld(slug, title):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Hakuba Snow Compass", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"},
        {"@type": "ListItem", "position": 3, "name": title, "item": f"{SITE}/guides/{slug}"}]}


def related_p(slug):
    """'More guides' paragraph: same-category guides first, then the rest, 6 links + hub."""
    cat = next((c for s, _, c, _ in CATALOG if s == slug), None)
    same = [s for s, _, c, _ in CATALOG if c == cat and s != slug]
    other = [s for s, _, c, _ in CATALOG if c != cat and s != slug]
    picks = (same + other)[:6]
    links = " · ".join(f'<a href="/guides/{s}">{html.escape(TITLES[s])}</a>' for s in picks)
    return f'<p>More guides: <a href="/snow-report"><b>Snow report today</b></a> · {links} · <a href="/guides/"><b>All guides</b></a></p>'


def patch_guide(path):
    slug = path.stem
    if slug == "index" or slug not in TITLES:
        return False
    t = path.read_text(encoding="utf-8")
    o = t
    ld = json.dumps(breadcrumb_ld(slug, TITLES[slug]))
    tag = f'<script type="application/ld+json">{ld}</script>'
    t = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>\n?', "", t, flags=re.S)
    i = t.index('<script type="application/ld+json">')
    t = t[:i] + tag + "\n" + t[i:]
    t, n = re.subn(r"<p>More guides:.*?</p>", lambda m: related_p(slug), t, count=1, flags=re.S)
    if n == 0:
        t = t.replace("<footer>", "<footer>" + related_p(slug), 1)
    if t != o:
        path.write_text(t, encoding="utf-8")
    return t != o


def build_hub():
    head = (ROOT / "guides" / "hakuba-ski-snowboard-rental.html").read_text(encoding="utf-8")
    head = head.split("<h1>", 1)[0]
    head = re.sub(r"<title>.*?</title>", "<title>Hakuba Ski Trip Guides 2026-27 · Hakuba Snow Compass</title>", head, flags=re.S)
    desc = "Free English guides for a Hakuba Valley ski trip 2026-27: opening dates, lift tickets, getting there, where to stay, food, onsen and rest-day ideas."
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}/guides/">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Hakuba Ski Trip Guides 2026-27">', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{SITE}/guides/">', head)
    coll = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Hakuba Ski Trip Guides 2026-27", "description": desc,
            "url": SITE + "/guides/", "isPartOf": {"@type": "WebSite", "name": "Hakuba Snow Compass", "url": SITE + "/"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Hakuba Snow Compass", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"}]}
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", head, flags=re.S)
    head = head.replace("<style>", f'<script type="application/ld+json">{json.dumps(coll)}</script>\n<script type="application/ld+json">{json.dumps(bc)}</script>\n<style>', 1)
    body = ['<h1>Hakuba Ski Trip Guides</h1>',
            '<p class="lead">Free, independent English guides for skiing and snowboarding in Hakuba Valley this season. Dates, prices and rules come from official sources and are checked again when they change.</p>']
    for c in CATS:
        body.append(f"<h2>{html.escape(c)}</h2>")
        for s, t, cc, b in CATALOG:
            if cc == c:
                body.append(f'<div class="opt"><h2><a href="/guides/{s}">{html.escape(t)}</a></h2><p>{html.escape(b)}</p></div>')
    body.append('<a class="cta" href="/"><b>Where should you ski tomorrow? →</b><span>Hakuba Snow Compass ranks all 10 resorts every hour on snow, wind and lift status.</span></a>')
    foot = ('<footer><p>Some links in the guides are affiliate links: we may earn a small commission at no extra cost to you. '
            'Hakuba Snow Compass is independent and not affiliated with Hakuba Valley or the resorts. '
            '<a href="/about">About</a> · <a href="/privacy">Privacy</a> · <a href="/contact">Contact</a></p></footer>\n</div>\n</body></html>\n')
    (ROOT / "guides" / "index.html").write_text(head + "\n".join(body) + "\n" + foot, encoding="utf-8")


def update_sitemap():
    p = ROOT / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    loc = f"{SITE}/guides/"
    if f"<loc>{loc}</loc>" not in s:
        first = s.index("  <url><loc>" + SITE + "/guides/")
        s = s[:first] + f"  <url><loc>{loc}</loc><lastmod>2026-12-23</lastmod><changefreq>weekly</changefreq></url>\n" + s[first:]
        p.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    changed = [p.name for p in sorted((ROOT / "guides").glob("*.html")) if patch_guide(p)]
    build_hub()
    update_sitemap()
    print("patched:", len(changed), "hub built")
