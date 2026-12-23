#!/usr/bin/env python3
"""Build snow-report.html ("Hakuba snow report today") from the data branch.

Run twice a day by .github/workflows/snow-report.yml. Every sentence comes from lifts.json / forecast7.json /
resorts.json, so nothing needs editing by hand. If the lift reading is old, or was taken outside lift hours
(when every lift reads closed), the page is left as it is.
Usage: build_snow_report.py <dir with lifts.json and forecast7.json> [--force]
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_guides_hub as hub  # noqa: E402

SITE, URL = hub.SITE, hub.SITE + "/snow-report"
JST = dt.timezone(dt.timedelta(hours=9))
SHORT = {"happo": "Happo-one", "goryu": "Hakuba Goryu", "hakuba47": "Hakuba47", "iwatake": "Iwatake", "tsugaike": "Tsugaike",
         "norikura": "Norikura", "cortina": "Cortina", "kashimayari": "Kashimayari", "jigatake": "Jiigatake", "sanosaka": "Sanosaka"}
e = html.escape


def join(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def cm(v, zero="0 cm"):
    return "–" if v is None else (zero if v == 0 else f"{v:.0f} cm")


def main():
    src = pathlib.Path(sys.argv[1])
    lifts = json.loads((src / "lifts.json").read_text(encoding="utf-8"))
    at = dt.datetime.fromisoformat(lifts["fetched_at"]).astimezone(JST)
    now = dt.datetime.now(JST)
    if "--force" not in sys.argv and (now - at > dt.timedelta(hours=4) or not 9 <= at.hour <= 15):
        print("Lift reading is old or outside lift hours; page left unchanged:", at); return
    L = lifts["resorts"]
    season = {r["id"]: r["season"] for r in json.loads((ROOT / "data/resorts.json").read_text(encoding="utf-8"))["resorts"]}
    try:
        fc = json.loads((src / "forecast7.json").read_text(encoding="utf-8"))
        days = fc["days"]; i0 = days.index(at.date().isoformat())
        if len(days) - i0 < 4: raise ValueError
    except (OSError, ValueError, KeyError):
        fc = None
    ids = [i for i in SHORT if i in L]
    ids.sort(key=lambda i: (-(L[i]["open"] > 0), -((L[i].get("snow") or {}).get("depth_cm") or 0)))
    running = [i for i in ids if L[i]["open"] > 0]
    day, clock = f"{at:%A} {at.day} {at:%B %Y}", f"{at:%H:%M}"

    def next3(i):
        r = fc and fc["resorts"].get(i)
        return sum(x or 0 for x in r["snow"][i0 + 1:i0 + 4]) if r else None

    rows = ""
    for i in ids:
        s = L[i].get("snow") or {}
        state = f'{L[i]["open"]}/{L[i]["total"]} lifts' if L[i]["open"] else ("Not open yet" if season[i].get("status") != "opened" and not L[i].get("last_open") else "No lifts")
        rows += (f'<tr data-id="{i}"><td>{e(SHORT[i])}</td><td class="st {"open" if L[i]["open"] else "soon"}">{state}</td>'
                 f'<td class="n">{cm(s.get("depth_cm"))}</td><td class="n">{cm(s.get("new_cm"))}</td>' + (f'<td class="n">{cm(next3(i))}</td>' if fc else "") + "</tr>\n")

    if running:
        lead = f"At the {clock} check on {day}, {len(running)} of Hakuba Valley's 10 resorts had lifts running: {join([SHORT[i] for i in running])}."
    else:
        lead = f"At the {clock} check on {day}, no lifts were running at any of Hakuba Valley's 10 resorts."
    depths = [i for i in ids if (L[i].get("snow") or {}).get("depth_cm")]
    if depths:
        top = max(depths, key=lambda i: L[i]["snow"]["depth_cm"])
        lead += f" The deepest reported snow is {L[top]['snow']['depth_cm']:.0f} cm at {SHORT[top]}."
    fresh = sorted((i for i in ids if (L[i].get("snow") or {}).get("new_cm")), key=lambda i: -L[i]["snow"]["new_cm"])
    lead += (" New snow was reported at " + join([f"{SHORT[i]} ({L[i]['snow']['new_cm']:.0f} cm)" for i in fresh[:4]]) + ".") if fresh else " No resort reported new snow at this check."

    outlook, faq_fc = "", ""
    if fc:
        pick = [i for i in ("happo", "tsugaike", "cortina", "kashimayari") if i in fc["resorts"]]
        head = "".join(f'<th class="n">{e(SHORT[i])}</th>' for i in pick)
        body = ""
        for k in range(i0, len(days)):
            d = dt.date.fromisoformat(days[k])
            body += f"<tr><td style=\"white-space:nowrap\">{d:%a} {d.day} {d:%b}</td>" + "".join(f'<td class="n">{cm(fc["resorts"][i]["snow"][k])}</td>' for i in pick) + "</tr>\n"
        k = max(range(i0 + 1, len(days)), key=lambda k: fc["resorts"][pick[0]]["snow"][k] or 0)
        amount, d = fc["resorts"][pick[0]]["snow"][k] or 0, dt.date.fromisoformat(days[k])
        soon = next((x for x in range(i0 + 1, len(days)) if (fc["resorts"][pick[0]]["snow"][x] or 0) >= 3), None)
        nxt = ""
        if soon is not None and soon != k:
            s_d = dt.date.fromisoformat(days[soon])
            nxt = f"The next snowfall of 3 cm or more at the top of Happo-one is forecast for {s_d:%A} {s_d.day} {s_d:%B} (about {fc['resorts'][pick[0]]['snow'][soon]:.0f} cm). "
        faq_fc = (nxt + f"The forecast has the most snow at the top of Happo-one on {d:%A} {d.day} {d:%B}, at about {amount:.0f} cm. Forecasts change, especially beyond three days."
                  if amount >= 3 else "The forecast shows little or no new snow at the top of Happo-one over the next few days. Forecasts change, so check again tomorrow.")
        outlook = f'''<h2>Snow forecast for the next days</h2>
<p>{faq_fc}</p>
<table><thead><tr><th>Day</th>{head}</tr></thead><tbody>
{body}</tbody></table>
<p class="note">Model forecast of new snow near the summits, from Open-Meteo. Lower slopes usually get less, and it can fall as rain when it is warm.</p>
'''
    faq = [("Is Hakuba open for skiing today?", lead.split(" The deepest")[0].split(" No resort")[0].split(" New snow")[0] + " Some resorts run only a few lifts, and wind can stop them during the day, so check the official status before you leave.")]
    if faq_fc: faq.append(("When will it snow next in Hakuba?", faq_fc))
    title = "Hakuba Snow Report Today: Open Lifts, Snow Depth, Forecast"
    desc = f"Hakuba snow report for {at:%a} {at.day} {at:%b %Y}: lifts running at {len(running)} of 10 resorts, reported snow depth, new snow and the forecast. Updated daily."
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": URL, "dateModified": at.isoformat(timespec="minutes")},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Hakuba Snow Compass", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Snow report", "item": URL}]}]

    guide = (ROOT / "guides/hakuba-in-january-and-february.html").read_text(encoding="utf-8")
    head = guide.split("<h1>", 1)[0]
    head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head)
    for attr, val in (('name="description"', desc), ('property="og:description"', desc), ('property="og:title"', title), ('property="og:url"', URL)):
        head = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + e(val), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + URL, head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", head, flags=re.S)
    head = head.replace("<style>", "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>\n' for x in ld) + "<style>", 1)
    foot = guide[guide.index("<footer>"):]

    page = f'''{head}<h1>Hakuba snow report today</h1>
<p class="lead">{e(lead)}</p>
<a class="cta" href="/"><b>Which resort is best today? →</b><span>The free Hakuba Snow Compass app ranks the running resorts every hour on snow, wind and lift status.</span></a>

<h2>Lifts and snow at all 10 resorts</h2>
<table><thead><tr><th>Resort</th><th>Lifts</th><th class="n">Depth</th><th class="n">New</th>{'<th class="n">Next 3 days</th>' if fc else ''}</tr></thead><tbody>
{rows}</tbody></table>
<p class="note">Lift check: <span id="at">{clock}, {at.day} {at:%B}</span> (Japan time). Lift, depth and new-snow figures are what each resort reports to Hakuba Valley. Each measures at a different spot, so compare depths loosely. An open lift can also be a gondola running for sightseeing only.</p>

{outlook}<h2>Planning around the report</h2>
<ul>
<li><strong>Not open yet?</strong> See the <a href="/guides/hakuba-opening-dates">opening dates and status of each resort</a>.</li>
<li><strong>Wind on the way?</strong> Upper lifts stop first. Read <a href="/guides/hakuba-wind-lift-closures">wind closures and your ticket</a>.</li>
<li><strong>Choosing by conditions:</strong> <a href="/guides/best-hakuba-resort-by-conditions">where to go on powder, windy and clear days</a>.</li>
<li><strong>Bad day for skiing?</strong> Try a <a href="/guides/hakuba-onsen-guide">hot spring</a> or one of our <a href="/guides/hakuba-rest-day">rest day ideas</a>.</li>
</ul>

<a class="cta" href="/go/gear.html?u=https%3A%2F%2Faffiliate.klook.com%2Fredirect%3Faid%3D145406%26aff_adid%3D1599735%26k_site%3Dhttps%253A%252F%252Fwww.klook.com%252Factivity%252F103260-spicy-ski-set-snowboard-set-rental-nagano-hakuba%252F" rel="sponsored"><b>Ski and board rental in Hakuba →</b><span>Reserve before you arrive · affiliate link</span></a>
<a class="cta" href="/go/agoda-hotels.html?u=https%3A%2F%2Fwww.dpbolvw.net%2Fclick-101944765-17374359%3Furl%3Dhttps%253A%252F%252Fwww.agoda.com%252Fcity%252Fhakuba-jp.html" rel="sponsored"><b>Compare Hakuba hotel prices on Agoda →</b><span>Stays across the valley · affiliate link</span></a>

<h2>Questions</h2>
{"".join(f"<p><strong>{e(q)}</strong><br>{e(a)}</p>" for q, a in faq)}
<p class="note">Sources: <a href="https://www.hakubavalley.com/en/weather_en/" rel="noopener">official Hakuba Valley lift and snow status</a> and <a href="https://open-meteo.com/" rel="noopener">Open-Meteo</a>. This page is generated automatically and is not a safety report. Check the official status before you travel.</p>
{foot.replace("</body>", """<script>
(function () {
  // Between rebuilds, refresh the lift column from the hourly feed (daytime readings only).
  fetch('https://raw.githubusercontent.com/gundamdplanetageekk-debug/hakuba-snow-compass/data/lifts.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(function (d) {
    var t = new Date(d.fetched_at), jst = new Date(t.getTime() + 9 * 36e5), h = jst.getUTCHours();
    if (Date.now() - t > 4 * 36e5 || h < 9 || h > 15) return;
    document.querySelectorAll('tr[data-id]').forEach(function (tr) {
      var r = d.resorts[tr.dataset.id], td = tr.querySelector('.st'); if (!r) return;
      if (r.open) { td.textContent = r.open + '/' + r.total + ' lifts'; td.className = 'st open'; }
      else if (td.classList.contains('open')) { td.textContent = 'No lifts'; td.className = 'st soon'; }
    });
    document.getElementById('at').textContent = jst.toISOString().slice(11, 16) + ', ' + jst.getUTCDate() + ' ' + jst.toLocaleDateString('en-GB', { month: 'long', timeZone: 'UTC' });
  }).catch(function () {});
})();
</script>
</body>""")}'''
    (ROOT / "snow-report.html").write_text(page, encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    entry = f"  <url><loc>{URL}</loc><lastmod>{at.date()}</lastmod><changefreq>daily</changefreq></url>\n"
    sm = re.sub(rf"  <url><loc>{re.escape(URL)}</loc>.*?</url>\n", "", sm).replace("</urlset>", entry + "</urlset>")
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("built", at)


if __name__ == "__main__":
    main()
