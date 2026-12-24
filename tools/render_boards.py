"""Claude Design のボード（design/*.dc.html）を PNG に書き出す。

使い方:
  pip install playwright && playwright install chromium
  npm i --prefix /tmp/fonts @fontsource/shippori-mincho-b1 @fontsource/cormorant-garamond @fontsource/noto-sans-jp @fontsource/gfs-didot
  python3 tools/render_boards.py design /tmp/out Hero Kings          # design/Hero.dc.html などを /tmp/out/Hero.png に
  python3 tools/render_boards.py design/karolinerna /tmp/out Karo1-01

Google Fonts に届かない環境でも描けるよう、npm の @fontsource から書体を読む（FONTS_DIR で場所を変えられる）。
アップロード画像（/_blob/<id>）は design/assets/<id>.png から読む。
"""
import os, re, sys, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = pathlib.Path(os.environ.get("FONTS_DIR", "/tmp/fonts/node_modules/@fontsource"))
ASSETS = ROOT / "design" / "assets"
CSS = ["shippori-mincho-b1/500.css", "shippori-mincho-b1/600.css", "shippori-mincho-b1/800.css",
       "cormorant-garamond/400-italic.css", "cormorant-garamond/500-italic.css", "cormorant-garamond/500.css",
       "noto-sans-jp/400.css", "noto-sans-jp/500.css", "gfs-didot/400.css"]
LINKS = "".join(f'<link rel="stylesheet" href="{(FONTS / c).as_uri()}">' for c in CSS if (FONTS / c).exists())
SIZES = {"Header": (1920, 1006)}  # 1280×670 以外のボード

def main():
    src, out, names = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3:]
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in names:
            html = (src / f"{n}.dc.html").read_text()
            html = html.replace('<script src="./support.js"></script>', "")
            html = re.sub(r'<link[^>]*fonts\.(googleapis|gstatic)[^>]*>', "", html)
            html = re.sub(r"/_blob/([0-9a-f]+)", lambda m: (ASSETS / f"{m[1]}.png").as_uri(), html)
            html = html.replace("<body>", "<body>" + LINKS, 1)
            w, h = SIZES.get(n, (1280, 670))
            tmp = out / f"{n}.html"; tmp.write_text(html)
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(1500)
            pg.screenshot(path=str(out / f"{n}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
            pg.close(); tmp.unlink(); print(n, w, h)
        b.close()

if __name__ == "__main__":
    main()
