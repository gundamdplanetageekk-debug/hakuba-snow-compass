#!/usr/bin/env python3
"""Build guides/hakuba-opening-dates.html from data/resorts.json.

The table is written into the HTML so search engines and no-JS readers see it.
A small script on the page re-reads resorts.json and the live lift feed so the
"Status" column flips to "Open now" on opening day without a rebuild.
Run again whenever data/resorts.json season dates change.
"""
import datetime as dt
import html
import json
import pathlib
import subprocess
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://hakubacompass.com"
SLUG = "guides/hakuba-opening-dates"
AID = "https://affiliate.klook.com/redirect?aid=145406&aff_adid={}&k_site={}"


def klook(adid, url):
    return AID.format(adid, urllib.parse.quote(url, safe=""))


def go(slug, url):
    return f"/go/{slug}.html?u={urllib.parse.quote(url, safe='')}"


OFFERS = [
    ("lift-goryu", klook(1601219, "https://www.klook.com/activity/82217-able-hakuba-goryu-hakuba47-ski-nagano"),
     "Goryu &amp; Hakuba47 lift ticket →", "Both have been open since 21 November. Skip the ticket window queue"),
    ("gear", klook(1599735, "https://www.klook.com/activity/103260-spicy-ski-set-snowboard-set-rental-nagano-hakuba/"),
     "Ski &amp; board rental in Hakuba →", "Reserve gear before the Christmas and New Year rush"),
    ("stays", klook(1601220, "https://www.klook.com/destination/p50304245-hakuba"),
     "Hotels and lodges in Hakuba →", "Stays and things to do across the valley"),
    ("agoda-hotels", "https://www.dpbolvw.net/click-101944765-17374359?url=https%3A%2F%2Fwww.agoda.com%2Fcity%2Fhakuba-jp.html",
     "Compare Hakuba hotel prices on Agoda →", "Hakuba stays, with prices side by side"),
]
GUIDE = go("guide", "https://hakubasnow.gumroad.com/l/hakuba-guide")


SHORT = {"happo": "Happo-one", "goryu": "Hakuba Goryu", "hakuba47": "Hakuba47", "iwatake": "Iwatake", "tsugaike": "Tsugaike",
         "norikura": "Norikura", "cortina": "Cortina", "kashimayari": "Kashimayari", "jigatake": "Jiigatake", "sanosaka": "Sanosaka"}


WORDS = ["None", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]


def load_lifts():
    """Latest lift feed: a file path as the first argument, else the data branch. None if neither is available."""
    try:
        if len(sys.argv) > 1:
            raw = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
        else:
            raw = subprocess.run(["git", "show", "origin/data:lifts.json"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        d = json.loads(raw)
        d["at"] = dt.datetime.fromisoformat(d["fetched_at"]).astimezone(dt.timezone(dt.timedelta(hours=9)))
        return d if dt.datetime.now(dt.timezone.utc) - d["at"] < dt.timedelta(hours=36) else None
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError):
        return None


def join(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def day(d):
    x = dt.date.fromisoformat(d) if isinstance(d, str) else d
    return f"{x.day} {x:%B}"


def has_run(r, lifts):
    """Opened this season: confirmed in resorts.json, or seen running in the lift feed."""
    return r["season"].get("status") == "opened" or bool(lifts and (lifts["resorts"].get(r["id"]) or {}).get("last_open"))


def situation(resorts, lifts):
    """The paragraph that says who is open. Written from data, so it does not go stale."""
    opened = [SHORT[r["id"]] for r in resorts if has_run(r, lifts)]
    waiting = [SHORT[r["id"]] for r in resorts if not has_run(r, lifts)]
    t = ("All 10 Hakuba Valley resorts have opened for the 2026-27 season." if not waiting else
         f"{WORDS[len(opened)]} of Hakuba Valley's 10 resorts have opened for the 2026-27 season: {join(opened)}. Still to be confirmed open: {join(waiting)}. Thin December snow delayed several of the lower resorts.")
    if lifts and 9 <= lifts["at"].hour <= 15:
        n = sum(1 for v in lifts["resorts"].values() if v["open"] > 0)
        t += f" At the {lifts['at']:%H:%M} check on {day(lifts['at'].date())}, lifts were running at {n} of the 10."
    return t


def resort_qa(resorts, lifts):
    """Questions people search for by resort name (shown on the page and in the FAQ data).
    "noticeText" in data/resorts.json holds the resort's latest own announcement."""
    by = {r["id"]: r for r in resorts}
    out = []
    for i in ("iwatake", "cortina", "norikura", "kashimayari"):
        s, name = by[i]["season"], SHORT[i]
        end = f" The season is planned to end on {day(s['close'])} {s['close'][:4]}." if s.get("close") else ""
        if has_run(by[i], lifts):
            a = f"{name} is open for the season."
        else:
            was = s.get("postponedFrom")
            a = (f"{name} planned to open on {day(was)} {was[:4]}, but a lack of snow delayed it. " if was else "") + (s.get("noticeText") or "No new date has been confirmed.")
        out.append((f"When does {name if i == 'kashimayari' else 'Hakuba ' + name} open in 2026-27?", a + end))
    out.insert(1, ("When did Hakuba47 open?", "Hakuba47 opened on Saturday 21 November 2026, the same day as Hakuba Goryu, which it connects to. It plans to run until 5 May 2027."))
    return out


def fmt(d):
    if not d:
        return "TBA"
    x = dt.date.fromisoformat(d)
    return x.strftime("%a %-d %b %Y")


def status(season, today, ran=False):
    o, c = season.get("open"), season.get("close")
    if c and today > c:
        return "Season ended", "end"
    if ran:
        return "Open", "open"
    if o and today >= o:  # a planned date passing is not proof that lifts are running
        return ("Open", "open") if season.get("status") == "opened" else ("Check status", "soon")
    if season.get("status") == "postponed" and not o:
        return "Postponed", "soon"
    if o:
        days = (dt.date.fromisoformat(o) - dt.date.fromisoformat(today)).days
        return f"Opens in {days} day{'s' if days != 1 else ''}", "soon"
    return "TBA", "soon"


def main():
    data = json.loads((ROOT / "data/resorts.json").read_text(encoding="utf-8"))
    resorts = data["resorts"]
    checked = data["_meta"]["season"].split("Checked ")[-1].strip(". ")
    lifts = load_lifts()
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
    now_text, qa = situation(resorts, lifts), resort_qa(resorts, lifts)
    rows = sorted(resorts, key=lambda r: (r["season"].get("open") or "9999", r["name"]))
    body = []
    for r in rows:
        s = r["season"]
        label, cls = status(s, today, has_run(r, lifts))
        name = html.escape(r["name"])
        if r.get("officialUrl"):
            name = f'<a href="{html.escape(r["officialUrl"])}" rel="noopener">{name}</a>'
        note = "" if s.get("status") == "opened" else " <small>(planned)</small>"
        opens = fmt(s.get("open")) + note
        if s.get("status") == "postponed" and not s.get("open"):
            was = dt.date.fromisoformat(s["postponedFrom"]).strftime("%-d %b")
            opens = f'New date TBA <small>(was {was})</small>'
        body.append(
            f'<tr data-id="{r["id"]}"><td>{name}' + (f'<br><small lang="ja">{html.escape(r["nameJa"])}</small>' if r["nameJa"] != r["name"].split()[0] else '') + '</td>'
            f'<td>{opens}</td><td>{fmt(s.get("close"))}</td>'
            f'<td class="st {cls}">{label}</td></tr>'
        )
    title = "Is Hakuba Open? 2026-27 Opening Dates for All 10 Ski Resorts"
    desc = ("See which of Hakuba's 10 ski resorts are open now, with lift status, 2026-27 opening and closing dates, "
            "and the latest on Iwatake, Cortina and Norikura.")
    ld = {
        "@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
        "dateModified": checked, "author": {"@type": "Organization", "name": "Hakuba Snow Compass"},
        "publisher": {"@type": "Organization", "name": "Hakuba Snow Compass"},
        "mainEntityOfPage": f"{SITE}/{SLUG}",
    }
    faq = {
        "@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": "When does the Hakuba ski season start in 2026-27?",
             "acceptedAnswer": {"@type": "Answer", "text": "The first resorts, Happo-one, Hakuba Goryu and Hakuba47, opened on 21 November 2026, followed by Tsugaike in early December. " + now_text}},
            *({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa),
            {"@type": "Question", "name": "Which Hakuba resorts stay open the longest?",
             "acceptedAnswer": {"@type": "Answer", "text": "Happo-one, Goryu, Hakuba47 and Tsugaike plan to run until early May 2027 (Golden Week). Smaller resorts usually close in late March or early April."}},
        ]}
    offers = "\n".join(
        f'<a class="cta" href="{html.escape(go(s, u))}" rel="sponsored"><b>{t}</b><span>{sub}</span></a>'
        for s, u, t, sub in OFFERS)
    page = f"""<!doctype html>
<html lang="en"><head>
<meta name="p:domain_verify" content="0b0e863b06a58cd6ec56631e818a3e24"/>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5430601809748856"
     crossorigin="anonymous"></script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/{SLUG}">
<meta property="og:type" content="article"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{SITE}/{SLUG}"><meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="apple-touch-icon" href="/icon-180.png">
<script type="application/ld+json">{json.dumps(ld)}</script>
<script type="application/ld+json">{json.dumps(faq)}</script>
<style>
:root{{--bg:#0b1622;--panel:#122233;--line:#24425f;--ink:#f1f7fc;--ink2:#a9c1d6;--ice:#7dd3fc}}
html,body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}}
.wrap{{max-width:720px;margin:0 auto;padding:20px 16px 48px}}
a{{color:var(--ice)}} header a{{text-decoration:none;font-weight:700;color:var(--ink)}}
h1{{font-size:28px;line-height:1.2;margin:20px 0 8px}} h2{{font-size:20px;margin:28px 0 8px}}
p.lead{{color:var(--ink2)}} small{{color:var(--ink2)}}
table{{width:100%;border-collapse:collapse;font-size:14px;margin:12px 0 8px}}
th{{background:var(--panel);text-align:left;padding:8px;border-bottom:1px solid var(--line)}} td{{padding:8px;border-bottom:1px solid var(--line);vertical-align:top}}
td.st{{font-weight:700;white-space:nowrap}} .st.open{{color:#4ade80}} .st.soon{{color:#fbbf24}} .st.end{{color:#94a3b8}}
.cta{{display:block;background:linear-gradient(135deg,#1b3a57,#122233);border:1px solid #38bdf8;border-radius:14px;padding:16px;margin:16px 0;text-decoration:none;color:var(--ink)}}
.cta b{{display:block;font-size:17px}} .cta span{{color:var(--ink2);font-size:14px}}
.note{{color:var(--ink2);font-size:13px}}
footer{{color:#6f8ca5;font-size:13px;margin-top:40px;border-top:1px solid var(--line);padding-top:16px}}
@media (max-width:520px){{table{{font-size:13px}} td,th{{padding:6px 4px}}}}
</style></head><body><div class="wrap">
<header><a href="/">❄ Hakuba Snow Compass</a></header>
<h1>Is Hakuba open? 2026-27 dates for all 10 ski resorts</h1>
<p class="lead">{html.escape(now_text)} Conditions change daily, so check again on the morning you ski.</p>
<a class="cta" href="/"><b>Which open resort is best today? →</b><span>The free Hakuba Snow Compass app ranks only the resorts that are running, every hour, on fresh snow, wind and lift status.</span></a>
<h2>Opening and closing dates, all 10 resorts</h2>
<table id="dates"><thead><tr><th>Resort</th><th>Opens</th><th>Closes</th><th>Status</th></tr></thead>
<tbody>
{chr(10).join(body)}
</tbody></table>
<p class="note">Dates are each resort's published plan for 2026-27, last updated <span id="checked">{checked}</span>. "Planned" dates depend on snow and can move. Early in the season only part of the mountain may be running, often just the upper slopes. Check the <a href="https://www.hakubavalley.com/en/weather_en/" rel="noopener">official Hakuba Valley lift status</a> on the day.</p>

<h2>Opening dates people ask about</h2>
{"".join(f"<p><strong>{html.escape(q)}</strong><br>{html.escape(a)}</p>" for q, a in qa)}

<p>Worried about thin cover? <a href="/guides/hakuba-no-snow">What to do when Hakuba is short of snow</a>: keep or cancel, where else to ski, and days out.</p>
<h2>Where to ski in early season</h2>
<ul>
<li><strong>Late November:</strong> Happo-one, Goryu and Hakuba47 open first because they reach the highest. Expect a limited number of runs, mostly up high. On some days you may need to ride the gondola back down.</li>
<li><strong>From 1 December:</strong> Tsugaike adds the valley's widest beginner slopes, a good pick for early-season lessons.</li>
<li><strong>Late December:</strong> the lower resorts open as their slopes fill in, and dates can slip by weeks in a thin year like this one. Until your nearest resort is confirmed open, plan to travel to Happo-one, Goryu, Hakuba47 or Tsugaike.</li>
<li><strong>Spring:</strong> Happo-one, Goryu, Hakuba47 and Tsugaike plan to run into Golden Week (early May), so they are the best bet for an April trip. Last spring some closed early, though: see <a href="/guides/hakuba-ski-season-end">when the season really ends</a>.</li>
</ul>
<p>Early season is quieter and cheaper than peak weeks, but snow cover is thin off the groomed runs. Stay on open trails and treat rocks and bushes under new snow as a real risk.</p>
{offers}

<h2>Hakuba Valley pass and opening day</h2>
<p>The Hakuba Valley ticket covers all 10 resorts, but a resort that has not opened yet adds nothing to it. Until more resorts are open, a single-resort ticket for Happo-one, or the joint Goryu &amp; Hakuba47 ticket, is usually the better buy. Check each resort's official page for current ticket prices.</p>
<a class="cta" href="{html.escape(GUIDE)}" rel="sponsored"><b>Get the full Hakuba Valley Ski Trip Guide 2026-27 · $12 →</b><span>40-page offline PDF: all 10 resorts, passes, getting there, stays, onsen, safety and phrase cards.</span></a>

<h2>Sources</h2>
<ul class="note">
<li><a href="https://www.hakubavalley.com/en/weather_en/" rel="noopener">Hakuba Valley: lift and weather status</a></li>
<li><a href="https://www.hakubaescal.com/winter-en/" rel="noopener">Hakuba Goryu</a> · <a href="https://iwatake-mountain-resort.com/" rel="noopener">Iwatake</a> · <a href="https://www.hakunori.com/" rel="noopener">Hakuba Norikura</a> · <a href="https://www.hgp.co.jp/cortina/ski/index.html" rel="noopener">Hakuba Cortina</a> · <a href="https://www.kashimayari.net/snow/" rel="noopener">Kashimayari</a> official sites</li>
<li>Postponement notices: <a href="https://jiigatake.com/news/26-27_open/" rel="noopener">Jiigatake (8 Dec, Japanese)</a> · <a href="https://www.hgp.co.jp/cortina/ski/" rel="noopener">Cortina (closed 12–25 Dec, Japanese)</a> · <a href="https://sanosaka.jp/" rel="noopener">Sanosaka (18 Dec, Japanese)</a> · <a href="https://www.snownavi.com/topics/news_26121802" rel="noopener">Iwatake opening day report (18 Dec, Japanese)</a> · <a href="https://www.hakunori.com/news/2887/" rel="noopener">Norikura (15 Dec, Japanese)</a> · <a href="https://info-otari.jp/2026/12/10/19225/" rel="noopener">Cortina and Norikura, Otari village (10 Dec, Japanese)</a></li>
</ul>

<footer><p>More guides: <a href="/guides/hakuba-with-kids">Hakuba with kids</a> · <a href="/guides/snow-monkey-day-trip-from-hakuba">Snow monkey day trip</a> · <a href="/guides/hakuba-lift-pass-prices">Lift pass prices 2026-27</a> · <a href="/guides/best-hakuba-resort-by-conditions">Best resort by conditions</a> · <a href="/guides/tokyo-to-hakuba">Tokyo to Hakuba</a> · <a href="/guides/hakuba-shuttle-bus">Shuttle buses</a> · <a href="/guides/hakuba-rest-day">Rest day</a></p>
<p>Some links are affiliate links: we may earn a small commission at no extra cost to you. Hakuba Snow Compass is independent and not affiliated with Hakuba Valley or the resorts. <a href="/about">About</a> · <a href="/privacy">Privacy</a> · <a href="/contact">Contact</a></p></footer>
</div>
<script>
(function () {{
  // Keep the Status column right without a rebuild: today's date in Japan + the live lift feed.
  var LIFTS = 'https://raw.githubusercontent.com/gundamdplanetageekk-debug/hakuba-snow-compass/data/lifts.json';
  var today = new Date().toLocaleDateString('sv', {{ timeZone: 'Asia/Tokyo' }});
  function j(u) {{ return fetch(u, {{ cache: 'no-cache' }}).then(function (r) {{ if (!r.ok) throw 0; return r.json(); }}); }}
  Promise.all([j('/data/resorts.json'), j(LIFTS).catch(function () {{ return null; }})]).then(function (a) {{
    var lifts = a[1] && (Date.now() - new Date(a[1].fetched_at)) < 6 * 36e5 ? a[1].resorts : null;
    a[0].resorts.forEach(function (r) {{
      var td = document.querySelector('tr[data-id="' + r.id + '"] td.st'); if (!td) return;
      var s = r.season || {{}}, t, c, live = lifts && lifts[r.id];
      if (s.close && today > s.close) {{ t = 'Season ended'; c = 'end'; }}
      else if ((s.open && today >= s.open && s.status === 'opened') || (live && (live.open > 0 || (live.last_open && (new Date(today) - new Date(live.last_open)) / 864e5 <= 3)))) {{ t = live && live.open > 0 ? 'Open · ' + live.open + '/' + live.total + ' lifts' : 'Open'; c = 'open'; }}
      else if (s.status === 'postponed' && !s.open) {{ t = 'Postponed'; c = 'soon'; }}
      else if (s.open && today >= s.open) {{ t = 'Check status'; c = 'soon'; }}
      else if (s.open) {{ var d = Math.round((new Date(s.open + 'T00:00:00+09:00') - new Date(today + 'T00:00:00+09:00')) / 864e5); t = 'Opens in ' + d + (d === 1 ? ' day' : ' days'); c = 'soon'; }}
      else {{ t = 'TBA'; c = 'soon'; }}
      td.textContent = t; td.className = 'st ' + c;
    }});
  }}).catch(function () {{}});
}})();
</script>
</body></html>
"""
    out = ROOT / (SLUG + ".html")
    out.write_text(page, encoding="utf-8")
    # keep breadcrumb data and the "More guides" footer in sync with the other guides
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import build_guides_hub
    build_guides_hub.patch_guide(out)
    print("wrote", SLUG)


if __name__ == "__main__":
    main()
