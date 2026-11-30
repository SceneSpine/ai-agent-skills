#!/usr/bin/env python3
"""
High-CTR E-Commerce Layout Suite Renderer & Editable SVG Exporter.
1) Injects product copy + clean AI background image into built-in HTML templates.
2) Renders pixel-perfect PNGs via Playwright + local Chrome (if available).
3) Always exports matching layered editable .svg files (compatible with Figma / Canva / Illustrator).
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
from pathlib import Path
from typing import Any

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

TEMPLATE_DIMENSIONS: dict[str, tuple[int, int]] = {
    "main_hero_tmall.html": (1200, 1200),
    "main_ctr_pdd.html": (1200, 1200),
    "cover_seed_douyin.html": (1080, 1440),
    "crossborder_aplus_amazon.html": (1600, 1600),
    "detail_5screen_long.html": (1125, 3600),
}


def to_data_uri(img_path: str) -> str:
    p = Path(img_path).expanduser().resolve()
    if not p.is_file():
        return img_path
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def render_html_from_template(template_name: str, data: dict[str, Any], bg_image: str) -> str:
    tpl_path = TEMPLATES_DIR / template_name
    if not tpl_path.is_file():
        raise SystemExit(f"模板不存在：{tpl_path}")
    raw = tpl_path.read_text(encoding="utf-8")
    badges = data.get("selling_points") or ["严选核心材质", "人体工学细节", "安心质保服务"]
    details = data.get("detail_descriptions") or [
        "精选高规原材料与精密表面处理，兼顾日常耐用度与高级手感。",
        "针对真实高频痛点深度优化结构细节，上手即享顺畅体验。",
        "出厂历经多道严苛品控测试，附带完善质保与贴心售后支持。",
    ]
    mapping = {
        "{{BG_IMAGE}}": to_data_uri(bg_image),
        "{{BRAND_TAG}}": html.escape(str(data.get("brand_tag", "旗舰严选"))),
        "{{HEADLINE}}": html.escape(str(data.get("headline", data.get("product_name", "高质感旗舰单品")))),
        "{{SUBHEAD}}": html.escape(str(data.get("subhead", "细节重构日常体验 · 开箱即享品质升级"))),
        "{{BADGE_1}}": html.escape(str(badges[0] if len(badges) > 0 else "")),
        "{{BADGE_2}}": html.escape(str(badges[1] if len(badges) > 1 else "")),
        "{{BADGE_3}}": html.escape(str(badges[2] if len(badges) > 2 else "")),
        "{{PRICE_LABEL}}": html.escape(str(data.get("price_label", "限时礼遇"))),
        "{{PRICE_VAL}}": html.escape(str(data.get("price_val", "¥199"))),
        "{{ACCENT_COLOR}}": str(data.get("accent_color", "#2563EB")),
        "{{DETAIL_POINT_1}}": html.escape(str(details[0] if len(details) > 0 else "")),
        "{{DETAIL_POINT_2}}": html.escape(str(details[1] if len(details) > 1 else "")),
        "{{DETAIL_POINT_3}}": html.escape(str(details[2] if len(details) > 2 else "")),
    }
    for k, v in mapping.items():
        raw = raw.replace(k, v)
    return raw


def export_editable_svg(template_name: str, data: dict[str, Any], bg_image: str, out_svg: Path) -> None:
    """Export a clean layered SVG with real editable <text> nodes for Figma/Canva."""
    w, h = TEMPLATE_DIMENSIONS.get(template_name, (1200, 1200))
    if template_name == "detail_5screen_long.html":
        h = 1380
    bg_uri = to_data_uri(bg_image)
    accent = str(data.get("accent_color", "#2563EB"))
    brand = html.escape(str(data.get("brand_tag", "旗舰严选")))
    headline = html.escape(str(data.get("headline", data.get("product_name", "旗舰单品"))))
    subhead = html.escape(str(data.get("subhead", "细节重构日常体验")))
    badges = [html.escape(str(x)) for x in (data.get("selling_points") or ["核心卖点1", "核心卖点2", "核心卖点3"])]
    price_label = html.escape(str(data.get("price_label", "限时礼遇")))
    price_val = html.escape(str(data.get("price_val", "¥199")))

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="topScrim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0F1218" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#0F1218" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="botScrim" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="#0F1218" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#0F1218" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <!-- Layer 1: Background Image -->
  <g id="layer-background">
    <image href="{bg_uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="{w}" height="{int(h*0.28)}" fill="url(#topScrim)"/>
    <rect x="0" y="{int(h*0.76)}" width="{w}" height="{int(h*0.24)}" fill="url(#botScrim)"/>
  </g>
  <!-- Layer 2: Editable Headline Block -->
  <g id="layer-headline" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">
    <rect x="64" y="56" width="260" height="48" rx="24" fill="#FFFFFF" fill-opacity="0.2" stroke="#FFFFFF" stroke-opacity="0.4"/>
    <text x="92" y="88" fill="#FFFFFF" font-size="24" font-weight="700">{brand}</text>
    <text x="64" y="182" fill="#FFFFFF" font-size="68" font-weight="900">{headline}</text>
    <text x="64" y="236" fill="#F1F5F9" font-size="30" font-weight="500">{subhead}</text>
  </g>
  <!-- Layer 3: Editable Selling Points & Price Badge -->
  <g id="layer-selling-points" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">
    <rect x="64" y="{h-132}" width="250" height="76" rx="16" fill="#FFFFFF" fill-opacity="0.94"/>
    <rect x="82" y="{h-108}" width="8" height="28" rx="4" fill="{accent}"/>
    <text x="104" y="{h-85}" fill="#111318" font-size="24" font-weight="800">{badges[0] if len(badges)>0 else ""}</text>

    <rect x="332" y="{h-132}" width="250" height="76" rx="16" fill="#FFFFFF" fill-opacity="0.94"/>
    <rect x="350" y="{h-108}" width="8" height="28" rx="4" fill="{accent}"/>
    <text x="372" y="{h-85}" fill="#111318" font-size="24" font-weight="800">{badges[1] if len(badges)>1 else ""}</text>

    <rect x="{w-270}" y="{h-140}" width="206" height="88" rx="18" fill="{accent}"/>
    <text x="{w-167}" y="{h-106}" text-anchor="middle" fill="#FFFFFF" font-size="20" font-weight="600">{price_label}</text>
    <text x="{w-167}" y="{h-68}" text-anchor="middle" fill="#FFFFFF" font-size="34" font-weight="900">{price_val}</text>
  </g>
</svg>
'''
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg, encoding="utf-8")


def render_png_via_playwright(html_file: Path, png_file: Path, width: int, height: int, full_page: bool = False) -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return False
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(channel="chrome", headless=True)
            except Exception:
                browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.goto(html_file.resolve().as_uri(), wait_until="networkidle")
            if full_page:
                page.locator("#render-root").screenshot(path=str(png_file))
            else:
                page.screenshot(path=str(png_file))
            browser.close()
        return True
    except Exception as exc:
        print(f"[WARN] Playwright PNG 渲染降级：{exc}")
        return False


def main() -> None:
    p = argparse.ArgumentParser(description="电商高转化版式合成器（PNG + Figma/Canva 可编辑 SVG）")
    p.add_argument("--brief", required=True, help="商品建档 JSON 路径")
    p.add_argument("--bg", required=True, help="无字商品场景底图路径")
    p.add_argument("--templates", nargs="+", default=["main_hero_tmall.html", "main_ctr_pdd.html", "cover_seed_douyin.html"], help="要合成的模板文件名列表")
    p.add_argument("--out-dir", required=True, help="成品输出目录")
    args = p.parse_args()

    brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []

    for tpl in args.templates:
        stem = Path(tpl).stem
        w, h = TEMPLATE_DIMENSIONS.get(tpl, (1200, 1200))
        html_out = out_dir / f"{stem}.html"
        svg_out = out_dir / f"{stem}_editable.svg"
        png_out = out_dir / f"{stem}.png"

        html_out.write_text(render_html_from_template(tpl, brief, args.bg), encoding="utf-8")
        export_editable_svg(tpl, brief, args.bg, svg_out)
        rendered_png = render_png_via_playwright(html_out, png_out, w, h, full_page=(tpl == "detail_5screen_long.html"))
        results.append({
            "template": tpl,
            "html": str(html_out),
            "editable_svg": str(svg_out),
            "png": str(png_out) if rendered_png else None,
        })

    print(json.dumps({"ok": True, "outputs": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
