"""Build poster.pdf (A4) from scripts/poster/poster.html.

The QR code points to https://hakubacompass.com/?src=shop so shop scans can be told apart.
Usage: python3 scripts/poster/build_poster.py   (needs `pip install qrcode` and Playwright)
"""
import pathlib
import qrcode
import qrcode.image.svg
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
URL = "https://hakubacompass.com/?src=shop"

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
qr.add_data(URL)
qr.make(fit=True)
svg = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).to_string(encoding="unicode")
html = (HERE / "poster.html").read_text(encoding="utf-8").replace("{{QR}}", svg)
out_html = HERE / "_poster_built.html"
out_html.write_text(html, encoding="utf-8")

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto(out_html.as_uri())
    pg.pdf(path=str(ROOT / "poster.pdf"), format="A4", print_background=True,
           margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
    b.close()
out_html.unlink()
print("wrote", ROOT / "poster.pdf")
