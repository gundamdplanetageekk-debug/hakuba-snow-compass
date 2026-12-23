#!/usr/bin/env python3
"""Write the readable activity guide into summer/index.html from summer/data/activities.json.
The live ranking needs JavaScript; this part is plain HTML. Run after editing the data."""
import html, json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((R / "summer/data/activities.json").read_text(encoding="utf-8"))
M = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
e = html.escape
def day(s): m, d = s.split("-"); return f"{int(d)} {M[int(m)-1]}"
def season(a):
    s = a["season"]
    if (s["from"], s["to"]) == ("01-01", "12-31"): return "All year"
    return f'{day(s["from"])} – {day(s["to"])}' + (" (2026 dates)" if s["kind"] == "confirmed" else " (typical)")
A = D["activities"]
rows = "".join(f'<tr><td><a href="#g-{a["id"]}">{e(a["name"])}</a></td><td>{season(a)}</td></tr>' for a in A)
items = "".join(
    f'<div class="card" id="g-{a["id"]}"><h3>{e(a["name"])}</h3><p>{e(a["blurb"])}</p><ul>'
    + "".join(f"<li>{e(f)}</li>" for f in a["facts"])
    + (f'<li>{e(a["season"]["note"])}</li>' if a["season"].get("note") else "")
    + f'</ul><p><a href="{e(a["official"])}" target="_blank" rel="noopener">Official information ↗</a></p></div>' for a in A)
block = f"""<!-- guide:start (scripts/build_summer_static.py) -->
  <section class="guide">
  <h2 class="sec">Plan ahead: the green season in Hakuba</h2>
  <div class="card">
    <p>The ranking above reads the forecast at three heights: about 2,060 m for the alpine trails, 825 m at Lake Aoki and 700 m in the village. That matters because the village can be warm and dry while the ridge is in cloud. If you are planning weeks ahead, start with the dates here. "Typical" means the usual window, so check the new season with the operator.</p>
    <table><thead><tr><th>Activity</th><th>Season</th></tr></thead><tbody>{rows}</tbody></table>
  </div>
  <div class="card"><h3>Which day for what?</h3><ul>
    <li><b>Clear morning:</b> go high first. Cloud often builds around the peaks after midday, so do Happo-ike or Tsugaike early and leave the village for the afternoon.</li>
    <li><b>Hot and calm:</b> Lake Aoki or canyoning. The lake is smoothest in the morning, before the wind picks up.</li>
    <li><b>Windy:</b> stay low. Gondolas and chairlifts can stop, and paddling gets hard work.</li>
    <li><b>Rain:</b> soak in an onsen, make soba, or visit the Olympic ski jump, which is partly indoors. After heavy rain, river trips may be cancelled because the water is too high.</li>
    <li><b>Thunder in the forecast:</b> avoid ridges, open marsh and the lake, and turn back early.</li>
  </ul></div>
  <h2 class="sec">The ten activities in detail</h2>
  {items}
  </section>
  <!-- guide:end -->"""
p = R / "summer/index.html"; t = p.read_text(encoding="utf-8")
if "<!-- guide:start" in t: t = re.sub(r"<!-- guide:start.*?<!-- guide:end -->", lambda _: block, t, flags=re.S)
else:
    k = '  <h2 class="sec">More free Japan travel tools</h2>'; assert k in t
    t = t.replace(k, "  " + block + "\n\n" + k, 1)
    t = t.replace("</style>", "  .guide p, .guide li, .guide td, .guide th { font-size: 14px; line-height: 1.55; color: var(--ink-2); }\n  .guide h3 { margin: 0 0 6px; font-size: 16.5px; } .guide p { margin: 0 0 8px; } .guide ul { margin: 0 0 8px; padding-left: 18px; }\n  .guide table { width: 100%; border-collapse: collapse; } .guide th, .guide td { text-align: left; padding: 7px 4px; border-top: 1px solid var(--line); vertical-align: top; }\n  .guide a { color: var(--green-dk); }\n</style>", 1)
    t = t.replace('<p><a id="winterFoot"', '<p><a href="/about">About</a> · <a href="/privacy">Privacy</a> · <a href="/contact">Contact</a></p>\n    <p><a id="winterFoot"', 1)
p.write_text(t, encoding="utf-8")
print("summer guide:", len(A), "activities")
