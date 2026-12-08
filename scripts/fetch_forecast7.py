#!/usr/bin/env python3
"""Fetch a 7-day DAILY outlook (summit elevation) for every Hakuba resort and save it as forecast7.json.

Small file (10 resorts x 7 days) read by the site's "7-day snow outlook" and by the snowfall guide.
Kept separate from weather.json (hourly, 3 past + 3 forecast days) so the ranking data stays small.
The file is refreshed at most every ~3 hours: the hourly workflow calls this, and it skips itself while the
existing file is fresh (use --force to override). One run = 10 API locations.

Usage:  python scripts/fetch_forecast7.py --resorts data/resorts.json --out _data/forecast7.json
Env:    OPEN_METEO_API_KEY  (optional; commercial endpoint, same as fetch_weather.py)
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

DAILY_VARS = ["snowfall_sum", "temperature_2m_max", "temperature_2m_min", "weather_code", "wind_gusts_10m_max"]
MIN_AGE_MIN = 170   # skip the request if the existing file is younger than this


def build_url(resorts, api_key=None):
    params = {
        "latitude": ",".join(str(r["coords"]["top"][0]) for r in resorts),
        "longitude": ",".join(str(r["coords"]["top"][1]) for r in resorts),
        "elevation": ",".join(str(r["top"]) for r in resorts),
        "daily": ",".join(DAILY_VARS),
        "timezone": "Asia/Tokyo", "forecast_days": 7, "wind_speed_unit": "kmh",
    }
    host = "https://api.open-meteo.com"
    if api_key:
        host = "https://customer-api.open-meteo.com"
        params["apikey"] = api_key
    return f"{host}/v1/forecast?{urllib.parse.urlencode(params)}"


def fetch(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "hakuba-snow-compass/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except Exception as exc:
            if i == tries - 1:
                raise
            print(f"retry {i + 1}: {exc}", file=sys.stderr)
            time.sleep(15 * (i + 1))


def r1(v):
    return None if v is None else round(float(v), 1)


def build_payload(resorts, data, key=None):
    """Turn Open-Meteo's list (one object per location, same order as resorts) into the compact file."""
    if isinstance(data, dict):  # a single location comes back as a bare object
        data = [data]
    if not isinstance(data, list) or len(data) != len(resorts):
        raise ValueError(f"Unexpected payload: expected {len(resorts)} locations")
    days = data[0]["daily"]["time"]
    if len(days) < 7:
        raise ValueError("Fewer than 7 forecast days returned")
    out = {}
    for r, loc in zip(resorts, data):
        d = loc["daily"]
        if d["time"] != days:
            raise ValueError("Mismatched dates between locations")
        out[r["id"]] = {
            "snow": [r1(v) for v in d["snowfall_sum"]],
            "tmax": [r1(v) for v in d["temperature_2m_max"]],
            "tmin": [r1(v) for v in d["temperature_2m_min"]],
            "gust": [None if v is None else round(v) for v in d["wind_gusts_10m_max"]],
            "code": [None if v is None else int(v) for v in d["weather_code"]],
        }
    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "open-meteo" + (" (commercial)" if key else " (free)"),
        "elevation": "summit",
        "days": days,
        "resorts": out,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resorts", default="data/resorts.json")
    ap.add_argument("--out", default="data/forecast7.json")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if not a.force and os.path.exists(a.out):
        try:
            prev = json.load(open(a.out, encoding="utf-8"))
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(prev["fetched_at"])).total_seconds() / 60
            if age < MIN_AGE_MIN:
                print(f"{a.out} is {age:.0f} min old; skipping")
                return
        except Exception:
            pass  # unreadable or old format: refetch

    resorts = json.load(open(a.resorts, encoding="utf-8"))["resorts"]
    key = os.environ.get("OPEN_METEO_API_KEY") or None
    try:
        payload = build_payload(resorts, fetch(build_url(resorts, key)), key)
    except Exception as exc:
        sys.exit(f"forecast7 failed (previous file kept): {exc}")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    print(f"wrote {a.out}: {len(payload['resorts'])} resorts x {len(payload['days'])} days")


if __name__ == "__main__":
    main()
