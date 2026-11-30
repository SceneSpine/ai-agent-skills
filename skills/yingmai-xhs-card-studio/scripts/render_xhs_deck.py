#!/usr/bin/env python3
"""
Xiaohongshu 3:4 (1080x1440) Carousel Deck Renderer & Editable Cover SVG Exporter.
Supports 4 themes: magazine, apple, memo, geek.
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

THEMES: dict[str, dict[str, str]] = {
    "magazine": {
        "BG_COLOR": "#18181B", "TEXT_COLOR": "#FFFFFF",
        "ACCENT_BG": "#F4C542", "ACCENT_TEXT": "#111318",
        "TITLE_SHADOW": "0 8px 32px rgba(0,0,0,0.38)",
        "CARD_BG": "rgba(255,255,255,0.92)", "CARD_BORDER": "#FFFFFF", "CARD_TEXT": "#111318",
        "SLIDE_BG": "#FAF8F5", "SLIDE_TEXT": "#18181B", "DIVIDER": "#18181B",
        "ITEM_BG": "#FFFFFF", "ITEM_BORDER": "#18181B",
        "TIP_BG": "#18181B", "TIP_TEXT": "#FDE68A",
    },
    "apple": {
        "BG_COLOR": "#F5F5F7", "TEXT_COLOR": "#1D1D1F",
        "ACCENT_BG": "#0071E3", "ACCENT_TEXT": "#FFFFFF",
        "TITLE_SHADOW": "none",
        "CARD_BG": "#FFFFFF", "CARD_BORDER": "#E5E5EA", "CARD_TEXT": "#1D1D1F",
        "SLIDE_BG": "#F5F5F7", "SLIDE_TEXT": "#1D1D1F", "DIVIDER": "#D2D2D7",
        "ITEM_BG": "#FFFFFF", "ITEM_BORDER": "#E5E5EA",
        "TIP_BG": "#E8F1FD", "TIP_TEXT": "#0051A8",
    },
    "memo": {
        "BG_COLOR": "#FFFDF5", "TEXT_COLOR": "#292524",
        "ACCENT_BG": "#F59E0B", "ACCENT_TEXT": "#FFFFFF",
        "TITLE_SHADOW": "none",
        "CARD_BG": "#FEF3C7", "CARD_BORDER": "#F59E0B", "CARD_TEXT": "#292524",
        "SLIDE_BG": "#FFFDF5", "SLIDE_TEXT": "#292524", "DIVIDER": "#FCD34D",
        "ITEM_BG": "#FFFFFF", "ITEM_BORDER": "#FDE68A",
        "TIP_BG": "#FEF3C7", "TIP_TEXT": "#92400E",
    },
    "geek": {
        "BG_COLOR": "#0B0E14", "TEXT_COLOR": "#F8FAFC",
        "ACCENT_BG": "#F4C542", "ACCENT_TEXT": "#0B0E14",
        "TITLE_SHADOW": "0 4px 20px rgba(0,0,0,0.5)",
        "CARD_BG": "rgba(30,41,59,0.88)", "CARD_BORDER": "#334155", "CARD_TEXT": "#F8FAFC",
        "SLIDE_BG": "#0B0E14", "SLIDE_TEXT": "#F8FAFC", "DIVIDER": "#334155",
        "ITEM_BG": "#161B26", "ITEM_BORDER": "#334155",
        "TIP_BG": "#1E293B", "TIP_TEXT": "#F4C542",
    },
}


def to_data_uri(path_str: str | None) -> str:
    if not path_str:
        return ""
    p = Path(path_str).expanduser().resolve()
    if not p.is_file():
        return ""
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def fill_template(name: str, mapping: dict[str, str]) -> str:
    text = (TEMPLATES_DIR / name).read_text(encoding="utf-8")
    for k, v in mapping.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def export_cover_svg(deck: dict[str, Any], bg_uri: str, theme: dict[str, str], out_svg: Path) -> None:
    lines = str(deck.get("cover_title", deck.get("title", ""))).splitlines()[:3]
    title_tspans = "".join(
        f'<tspan x="74" dy="{0 if i == 0 else 104}">{html.escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )
    bg_layer = f'<image href="{bg_uri}" x="0" y="0" width="1080" height="1440" preserveAspectRatio="xMidYMid slice"/><rect width="1080" height="1440" fill="#101216" fill-opacity="0.42"/>' if bg_uri else f'<rect width="1080" height="1440" fill="{theme["BG_COLOR"]}"/>'
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440">
  <g id="layer-bg">{bg_layer}</g>
  <g id="layer-copy" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">
    <rect x="74" y="84" width="320" height="54" rx="27" fill="{theme["ACCENT_BG"]}"/>
    <text x="102" y="120" fill="{theme["ACCENT_TEXT"]}" font-size="26" font-weight="800">{html.escape(str(deck.get("kicker", "实战拆解")))}</text>
    <text x="74" y="260" fill="{theme["TEXT_COLOR"]}" font-size="82" font-weight="900">{title_tspans}</text>
    <text x="74" y="520" fill="{theme["TEXT_COLOR"]}" font-size="34" font-weight="600" opacity="0.9">{html.escape(str(deck.get("cover_subtitle", "")))}</text>
  </g>
</svg>
'''
    out_svg.write_text(svg, encoding="utf-8")


def render_html_list(items: list[tuple[Path, Path]]) -> list[str]:
    rendered: list[str] = []
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return rendered
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=1)
        for html_p, png_p in items:
            page.goto(html_p.resolve().as_uri(), wait_until="networkidle")
            page.screenshot(path=str(png_p))
            rendered.append(str(png_p))
        browser.close()
    return rendered


def main() -> None:
    p = argparse.ArgumentParser(description="小红书 3:4（1080×1440）轮播套图渲染器")
    p.add_argument("--deck", required=True)
    p.add_argument("--bg", default=None, help="封面无字摄影底图（可选）")
    p.add_argument("--out-dir", required=True)
    args = p.parse_args()

    deck = json.loads(Path(args.deck).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    theme_name = deck.get("theme", "magazine")
    theme = THEMES.get(theme_name, THEMES["magazine"])
    bg_uri = to_data_uri(args.bg)

    jobs: list[tuple[Path, Path]] = []

    # 1. Cover
    cover_map = dict(theme)
    cover_map.update({
        "BG_IMAGE": bg_uri,
        "HAS_BG": "block" if bg_uri else "none",
        "KICKER": html.escape(str(deck.get("kicker", "干货实测"))),
        "COVER_TITLE": html.escape(str(deck.get("cover_title", deck.get("title", "")))),
        "COVER_SUBTITLE": html.escape(str(deck.get("cover_subtitle", ""))),
    })
    if bg_uri and theme_name != "magazine":
        cover_map["TEXT_COLOR"] = "#FFFFFF"
        cover_map["TITLE_SHADOW"] = "0 6px 26px rgba(0,0,0,0.4)"
    c_html = out_dir / "01_cover.html"
    c_html.write_text(fill_template("cover_magazine.html", cover_map), encoding="utf-8")
    export_cover_svg(deck, bg_uri, cover_map, out_dir / "01_cover_editable.svg")
    jobs.append((c_html, out_dir / "01_cover.png"))

    # 2. Content slides
    slides = deck.get("slides") or []
    total_pages = len(slides) + 2
    for idx, sl in enumerate(slides, start=1):
        bullets_html = "".join(
            f'<div class="bullet-item"><span class="dot"></span><span>{html.escape(str(b))}</span></div>'
            for b in (sl.get("bullets") or [])
        )
        s_map = dict(theme)
        s_map.update({
            "TAG": html.escape(str(sl.get("tag", f"POINT 0{idx}"))),
            "PAGE_INDICATOR": f"{idx+1:02d} / {total_pages:02d}",
            "HEADING": html.escape(str(sl.get("heading", ""))),
            "BULLETS_HTML": bullets_html,
            "TIP": html.escape(str(sl.get("tip", "建议先收藏，实际操作时对照一步步落地"))),
        })
        s_html = out_dir / f"{idx+1:02d}_slide_{idx}.html"
        s_html.write_text(fill_template("slide_content.html", s_map), encoding="utf-8")
        jobs.append((s_html, out_dir / f"{idx+1:02d}_slide_{idx}.png"))

    # 3. CTA End slide
    e_map = dict(theme)
    e_map.update({
        "CTA_TITLE": html.escape(str(deck.get("cta_title", "觉得有用先点个收藏防走丢"))),
        "CTA_SUBTITLE": html.escape(str(deck.get("cta_subtitle", "评论区告诉我你想看哪类实操拆解，下期安排！"))),
    })
    e_html = out_dir / "99_cta_end.html"
    e_html.write_text(fill_template("slide_cta_end.html", e_map), encoding="utf-8")
    jobs.append((e_html, out_dir / "99_cta_end.png"))

    pngs = render_html_list(jobs)

    # 4. Copy file
    tags_str = " ".join(deck.get("hashtags") or [])
    copy_txt = f"{deck.get('title', '')}\n\n{deck.get('caption', '')}\n\n{tags_str}\n"
    (out_dir / "post_copy.txt").write_text(copy_txt, encoding="utf-8")

    print(json.dumps({"ok": True, "pngs": pngs, "editable_svg": str(out_dir / "01_cover_editable.svg"), "copy": str(out_dir / "post_copy.txt")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
