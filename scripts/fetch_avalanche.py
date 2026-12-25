#!/usr/bin/env python3
"""Fetch the Hakuba danger rating from the Japan Avalanche Network (JAN) API and save avalanche.json.

Rules we follow (JAN usage rules): show ratings only until their expires_at (22:00 JST on the issue day), never keep
expired ratings (this file is overwritten on every run with exactly what the API returns, so an expired or missing
bulletin becomes null), and show the rating unchanged (level, colour, name).

The API needs no key. It is cached for 15 minutes on JAN's side.
Usage:  python scripts/fetch_avalanche.py --out _data/avalanche.json
Exit code 1 on a network or format error (the workflow step is continue-on-error, so the previous file stays).
"""
import argparse, json, sys, time, urllib.request
from datetime import datetime, timezone

URL = "https://data.nadare.jp/api/v1/latest_avalanche_informations"
AREA = "hakuba"


def fetch(tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "hakuba-snow-compass/1.0 (+https://hakubacompass.com)"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except Exception as exc:
            if i == tries - 1:
                raise
            print(f"retry {i + 1}: {exc}", file=sys.stderr)
            time.sleep(10 * (i + 1))


def band(b):
    if not isinstance(b, dict):
        return {"level": None, "color": None}
    lv = b.get("level")
    return {"level": lv if isinstance(lv, int) and 1 <= lv <= 5 else None, "color": b.get("color")}


def build(data):
    areas = data.get("avalanche_areas") if isinstance(data, dict) else None
    if not isinstance(areas, list):
        raise ValueError("Unexpected payload: no avalanche_areas")
    area = next((a for a in areas if a.get("code") == AREA), None)
    if area is None:
        raise ValueError("Hakuba area not found")
    info = area.get("avalanche_information")
    out = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": "Japan Avalanche Network (JAN)", "info": None}
    if info:
        out["info"] = {
            "announced_at": info.get("announced_at"), "expires_at": info.get("expires_at"),
            "url_en": info.get("url_en"), "url_ja": info.get("url_ja"),
            "alpine": band(info.get("alpine")), "treeline": band(info.get("treeline")), "below_treeline": band(info.get("below_treeline")),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = build(fetch())
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("avalanche.json written; bulletin:", "yes" if payload["info"] else "none")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("fetch_avalanche failed:", exc, file=sys.stderr)
        sys.exit(1)
