#!/usr/bin/env python3
"""Render a menu/delivery food card, editable SVG and optional 1800x1400 PNG."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path

def uri(path: Path) -> str:
    b = path.read_bytes()
    mime = "image/png" if b.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(b).decode()

def dims(path: Path) -> tuple[int, int]:
    import struct
    b = path.read_bytes()
    if b.startswith(b"\x89PNG"):
        return struct.unpack(">II", b[16:24])
    i = 2
    while i + 9 < len(b):
        if b[i] != 255:
            i += 1
            continue
        marker = b[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    raise SystemExit("Corrupt image")

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--png", action="store_true")
    p.add_argument("--chrome")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    for job in plan["jobs"]:
        dims(a.plan.parent / job["output"])
        if job["state"] != "succeeded":
            raise SystemExit("Incomplete food shot: " + job["id"])
    source = Path(plan["reference_images"][0]["path"])
    hero = a.plan.parent / next(j["output"] for j in plan["jobs"] if j["shot"] == "hero")
    delivery = a.plan.parent / next(j["output"] for j in plan["jobs"] if j["shot"] == "delivery")
    detail = a.plan.parent / next(j["output"] for j in plan["jobs"] if j["shot"] == "detail")
    panels = f"""<section class="source"><div class="eyebrow">BEFORE / 手机原图</div><img alt="菜品原图" src="{uri(source)}"><p>以原图可见食材、份量与器型为事实依据。</p></section>
<section class="hero"><div class="eyebrow">01 / MENU HERO</div><img alt="菜单主视觉" src="{uri(hero)}"><h2>{html.escape(plan['dish'])}</h2><div class="price">{html.escape(plan['price'])}</div><p>真实生成 · 商业美食布光 · 保留原菜品组成</p></section>
<section><div class="eyebrow">02 / DELIVERY THUMB</div><img alt="外卖缩略图" src="{uri(delivery)}"><h3>小尺寸也看得清</h3><p>主体集中、边缘留安全区，适配外卖列表与点餐页。</p></section>
<section><div class="eyebrow">03 / TEXTURE</div><img alt="质感细节" src="{uri(detail)}"><h3>放大有食欲</h3><p>蒸汽、酱汁与食材纹理用于详情页第二屏。</p></section>"""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
           '<rect width="1800" height="1400" fill="#191612"/>',
           '<g id="typography" font-family="PingFang SC,Arial" fill="#fff7ea">',
           '<text x="64" y="76" font-size="16" letter-spacing="4">YINGMAI / FOOD MENU STUDIO</text>',
           f'<text x="64" y="164" font-size="62" font-family="Songti SC,Georgia">{html.escape(plan["dish"])}</text>',
           f'<text x="1540" y="160" font-size="54" fill="#f2b544" text-anchor="end">{html.escape(plan["price"])}</text>',
           f'<text x="64" y="208" font-size="20" fill="#c9bead">手机原图 → 高食欲商业成片 · {html.escape(plan["category_label"])} · {html.escape(plan["platform"])}</text></g>',
           f'<g id="source"><image x="64" y="270" width="300" height="300" href="{uri(source)}"/><text x="64" y="600" font-size="17" fill="#c9bead" font-family="Arial">SOURCE</text></g>',
           f'<g id="hero"><image x="390" y="270" width="610" height="610" href="{uri(hero)}"/></g>',
           f'<g id="delivery"><image x="1026" y="270" width="340" height="340" href="{uri(delivery)}"/><text x="1026" y="642" font-size="17" fill="#c9bead" font-family="Arial">DELIVERY</text></g>',
           f'<g id="detail"><image x="1386" y="270" width="350" height="350" href="{uri(detail)}"/><text x="1386" y="652" font-size="17" fill="#c9bead" font-family="Arial">TEXTURE</text></g>',
           '<g id="rule" stroke="#40392e"><line x1="64" y1="760" x2="1736" y2="760"/></g>',
           '<g id="notes" font-family="Arial" fill="#c9bead" font-size="18">',
           '<text x="64" y="810">APPETITE SYSTEM / STEAM · GLOSS · CHAR · FRESH GARNISH</text>',
           '<text x="64" y="850">TEXT IS TYPESET, NEVER GENERATED INSIDE THE FOOD IMAGE</text></g>',
           '<text x="64" y="1326" font-family="Arial" font-size="16" fill="#8f8577">AI food visualization · ingredient availability and allergens must follow the actual menu · 影脉科技 Harvey AI 工坊</text></svg>']
    template = (Path(__file__).resolve().parents[1] / "templates/menu-board.html").read_text(encoding="utf-8")
    page = (template.replace("{{DISH}}", html.escape(plan["dish"]))
            .replace("{{PRICE}}", html.escape(plan["price"]))
            .replace("{{CATEGORY}}", html.escape(plan["category_label"]))
            .replace("{{PLATFORM}}", html.escape(plan["platform"]))
            .replace("{{PANELS}}", panels))
    (a.out / "menu-board.html").write_text(page, encoding="utf-8")
    (a.out / "menu-board.svg").write_text("\n".join(svg), encoding="utf-8")
    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready; PNG needs Chrome/Chromium.")
        target = (a.out / "menu-board.png").resolve()
        with tempfile.TemporaryDirectory(prefix="food-chrome-") as temp:
            command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                       "--allow-file-access-from-files", f"--user-data-dir={temp}", "--window-size=1800,1400",
                       "--force-device-scale-factor=1", "--virtual-time-budget=5000", f"--screenshot={target}",
                       (a.out / "menu-board.html").resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=70)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome render failed; HTML + SVG retained.")
        if dims(target) != (1800, 1400):
            raise SystemExit("Unexpected PNG dimensions")
    print(json.dumps({"out": str(a.out.resolve()), "files": [f.name for f in a.out.iterdir() if f.is_file()]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
