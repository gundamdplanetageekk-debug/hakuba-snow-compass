#!/usr/bin/env python3
"""Scrape live lift status from the official Hakuba Valley site into lifts.json.

hakubavalley.com publishes one "WEATHER & LIFT STATUS" page per resort, e.g.
  https://www.hakubavalley.com/en/weather_en/detail_hakuba47_en
with a table: lift name | current status | remarks.

The script discovers the per-resort pages from the index page (so URL changes don't break it),
parses every table row and counts OPEN vs total. Unknown layouts are skipped, never guessed.

Usage: python scripts/update_lifts.py --out _data/lifts.json
"""
import argparse, json, os, re, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

INDEX = "https://www.hakubavalley.com/en/weather_en/"
UA = {"User-Agent": "hakuba-snow-compass/1.0 (+lift status cache, 1 req/resort/hour)"}

# slug fragment in the detail URL -> resort id in resorts.json. Extend if the site adds new slugs.
SLUG_MAP = {
    "happo": "happo", "goryu": "goryu", "hakuba47": "hakuba47", "iwatake": "iwatake",
    "tsugaike": "tsugaike", "norikura": "norikura", "cortina": "cortina",
    "kashimayari": "kashimayari", "jigatake": "jigatake", "jiigatake": "jigatake", "sanosaka": "sanosaka",
}
OPEN_WORDS = ("open", "operating", "運行中", "営業中")
CLOSED_WORDS = ("closed", "suspended", "stop", "hold", "stand by", "standby", "運休", "停止", "準備中")


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows, self._row, self._cell, self._in = [], None, None, False
    def handle_starttag(self, tag, attrs):
        if tag == "tr": self._row = []
        elif tag in ("td", "th") and self._row is not None: self._cell, self._in = [], True
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._in:
            self._row.append(" ".join("".join(self._cell).split())); self._in = False
        elif tag == "tr" and self._row is not None:
            if self._row: self.rows.append(self._row)
            self._row = None
    def handle_data(self, data):
        if self._in: self._cell.append(data)


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if i == tries - 1: raise
            time.sleep(5 * (i + 1))


def classify(status):
    s = status.lower()
    if any(w in s for w in CLOSED_WORDS): return "closed"
    if any(w in s for w in OPEN_WORDS): return "open"
    return "unknown"


def num(v):
    m = re.search(r"-?\d+(?:\.\d+)?", v or "")
    return float(m.group()) if m else None


def parse_snow(head, row):
    """Official weather row: area | weather | temp | snow depth | today's snowfall | total snowfall | condition."""
    col = lambda *keys: next((row[i] for i, h in enumerate(head) if i < len(row) and any(k in h for k in keys)), "")
    depth = num(col("snow depth", "積雪"))
    return {"area": row[0], "weather": col("weather", "天気"), "temp": num(col("temp", "気温")),
            "depth_cm": depth, "new_cm": num(col("today", "本日", "新雪")), "condition": col("condition", "雪質")} if depth is not None or col("weather", "天気") else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="data/lifts.json"); a = ap.parse_args()
    html = get(INDEX)
    links = sorted(set(re.findall(r'href="([^"]*weather_en/detail_([a-z0-9]+)_en/?)"', html)))
    if not links:
        sys.exit("No resort detail links found on index page — layout changed, check INDEX/regex.")

    out = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": INDEX, "resorts": {}}
    for href, slug in links:
        rid = next((v for k, v in SLUG_MAP.items() if k in slug), None)
        if not rid: print(f"skip unknown slug {slug}", file=sys.stderr); continue
        url = href if href.startswith("http") else "https://www.hakubavalley.com" + href
        try:
            page = get(url); p = TableParser(); p.feed(page)
        except Exception as exc:
            print(f"{rid}: {exc}", file=sys.stderr); continue
        lifts, snow, mode, head = [], None, "lift", []
        for row in p.rows:
            first = row[0].lower() if row else ""
            if first in ("area / item", "エリア / 項目", "エリア/項目"):
                mode, head = "weather", [h.lower() for h in row]; continue
            if first in ("lift name", "リフト名"):
                mode = "lift"; continue
            if len(row) < 2 or "warning:" in first: continue
            if mode == "weather":
                if snow is None: snow = parse_snow(head, row)
                continue
            remarks = row[2] if len(row) > 2 else ""
            st = classify(row[1])
            # Lifts that run for sightseeing only (e.g. a gondola before the ski season opens) are not skiing.
            if st == "open" and re.search(r"sightseeing|観光", remarks, re.I): st = "closed"
            lifts.append({"name": row[0], "status": st, "raw": row[1], "remarks": remarks})
        if snow is not None:
            m = re.search(r"(\d{4}/\d{2}/\d{2} \d{2}:\d{2})\s*Update", page)
            if m: snow["updated"] = m.group(1)
        if lifts or snow:
            prev = out["resorts"].get(rid, {"lifts": []})
            all_lifts = prev["lifts"] + lifts
            out["resorts"][rid] = {
                "url": url, "lifts": all_lifts,
                "open": sum(1 for l in all_lifts if l["status"] == "open"),
                "hold": sum(1 for l in all_lifts if l["raw"].lower() in ("hold", "stand by", "standby")),
                "total": sum(1 for l in all_lifts if l["status"] != "unknown"),
                "snow": snow or prev.get("snow"),
            }
            r = out["resorts"][rid]
            print(f"{rid}: {r['open']}/{r['total']} open, snow {r['snow']}")

    # Remember when each resort last had a lift running, so pages can tell "closed tonight" from "not open yet".
    today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    try:
        seen = {k: v.get("last_open") for k, v in json.load(open(a.out, encoding="utf-8")).get("resorts", {}).items()}
    except (OSError, ValueError):
        seen = {}
    for rid, r in out["resorts"].items():
        # A lone gondola can be sightseeing only (Iwatake before its ski runs open), so it does not count as skiing.
        running = [l for l in r["lifts"] if l["status"] == "open"]
        skiing = len(running) > 1 or any("gondola" not in l["name"].lower() and "ゴンドラ" not in l["name"] for l in running)
        r["last_open"] = today if skiing else seen.get(rid)

    # A resort page that timed out keeps its previous reading for up to 3 h (marked stale) instead of vanishing.
    try:
        old = json.load(open(a.out, encoding="utf-8"))
        age_h = (datetime.now(timezone.utc) - datetime.fromisoformat(old["fetched_at"])).total_seconds() / 3600
        for rid, r in old.get("resorts", {}).items():
            if rid not in out["resorts"] and age_h + r.get("stale_h", 0) <= 3:
                out["resorts"][rid] = dict(r, stale_h=round(age_h + r.get("stale_h", 0), 2))
                print(f"{rid}: kept previous reading", file=sys.stderr)
    except (OSError, ValueError, KeyError):
        pass
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
