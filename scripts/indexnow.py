#!/usr/bin/env python3
"""Tell search engines which pages changed (IndexNow: Bing, Yandex, Naver, Seznam and others).

Google does not use IndexNow. It re-reads sitemap.xml by itself, helped by accurate <lastmod> dates.
Run by .github/workflows/indexnow.yml after each push. The key is public by design: it is served from the site root.
Usage: indexnow.py <site-url> <web-root-in-repo, "recent" or "-" for all> [changed files on stdin]
"""
import json, re, sys, time, urllib.error, urllib.request

KEY = "7f3c9a41d2e84b6fa05c1be87d60f392"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; site-owner-indexnow)", "Cache-Control": "no-cache"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def main():
    site, root = sys.argv[1].rstrip("/"), sys.argv[2]
    changed = [l.strip() for l in sys.stdin if l.strip()]
    for _ in range(10):  # wait until the deploy that carries the key file is live
        try:
            if get(f"{site}/{KEY}.txt").strip() == KEY: break
        except Exception as ex:
            print("waiting:", ex)
        time.sleep(30)
    else:
        sys.exit("Key file is not reachable on the live site.")
    urls = re.findall(r"<loc>(.*?)</loc>", get(site + "/sitemap.xml"))
    if root == "recent":  # pages whose sitemap date is today or yesterday
        since = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400))
        urls = [u for u, d in re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", get(site + "/sitemap.xml")) if d[:10] >= since]
    elif root != "-":
        prefix = "" if root == "." else root.rstrip("/") + "/"
        pages = {re.sub(r"(index)?\.html$", "", f[len(prefix):]).strip("/") for f in changed if f.startswith(prefix) and f.endswith(".html")}
        urls = [u for u in urls if u[len(site):].strip("/") in pages]
    if not urls:
        print("No changed pages in the sitemap."); return
    body = json.dumps({"host": site.split("//")[1], "key": KEY, "keyLocation": f"{site}/{KEY}.txt", "urlList": urls[:10000]}).encode()
    # The shared endpoint sometimes answers 403 although the key file is fine, so retry, then ask Bing directly.
    # A refused notice never affects the site itself: leave a warning in the log instead of failing the run.
    for n, api in enumerate(("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow", "https://api.indexnow.org/indexnow")):
        if n: time.sleep(45)
        req = urllib.request.Request(api, body, {"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print("submitted", len(urls), "URLs to", api, "HTTP", r.status); return
        except urllib.error.HTTPError as ex:
            print(api, "HTTP", ex.code, ex.read().decode("utf-8", "replace")[:300])
        except OSError as ex:
            print(api, ex)
    print("::warning::IndexNow did not accept the notice. The site is fine; the next push tries again.")


if __name__ == "__main__":
    main()
