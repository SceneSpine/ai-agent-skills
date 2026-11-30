#!/usr/bin/env python3
"""Compile a one-sentence brand brief into a deterministic VI system and mockup jobs."""
from __future__ import annotations
import argparse, colorsys, json, re
from pathlib import Path

STYLE = {
    "editorial": {"label": "编辑感 · Editorial", "sat": 0.42, "light": 0.86,
                  "cn": "思源宋体 / Source Han Serif", "en": "Cormorant Garamond + Inter",
                  "rule": "asymmetric editorial spacing, generous white space, serif-led hierarchy"},
    "minimal": {"label": "极简 · Swiss Minimal", "sat": 0.28, "light": 0.9,
                "cn": "思源黑体 / Source Han Sans", "en": "Helvetica Now + Inter",
                "rule": "strict modular grid, one dominant mark, restrained material palette"},
    "warm": {"label": "温度 · Warm Modern", "sat": 0.48, "light": 0.84,
             "cn": "霞鹜文楷 / LXGW WenKai", "en": "Fraunces + Manrope",
             "rule": "rounded geometry, tactile paper, warm neutral surfaces, humanist type"},
    "tech": {"label": "精密 · Precision Tech", "sat": 0.7, "light": 0.76,
             "cn": "苹方 / PingFang SC", "en": "Space Grotesk + IBM Plex Sans",
             "rule": "engineered grid, high-contrast accent, precise mono details"},
}
INDUSTRY_HUE = {
    "beauty": 332, "美妆": 332, "护肤": 332, "fashion": 8, "服装": 8, "珠宝": 42,
    "food": 24, "餐饮": 24, "咖啡": 28, "烘焙": 32, "tech": 216, "科技": 216,
    "saas": 226, "finance": 158, "金融": 158, "wellness": 132, "健康": 132,
    "interior": 34, "家居": 34, "design": 264, "设计": 264,
}

def hsl_hex(h: float, s: float, l: float) -> str:
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, max(0, min(1, l)), max(0, min(1, s)))
    return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))

def rgb(hex_value: str) -> tuple[int, int, int]:
    return tuple(int(hex_value[i:i + 2], 16) for i in (1, 3, 5))

def luminance(hex_value: str) -> float:
    def channel(v: float) -> float:
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(hex_value)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)

def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def infer_name(brief: str, explicit: str | None) -> str:
    if explicit and explicit.strip():
        return explicit.strip()
    patterns = [r"品牌名[：:\s]+[「“\"']?([A-Za-z0-9\u4e00-\u9fff·&.-]{2,24})",
                r"[「“\"']([A-Za-z0-9\u4e00-\u9fff·&.-]{2,24})[」”\"']",
                r"\b([A-Z][A-Z0-9&.-]{2,18})\b"]
    for pattern in patterns:
        match = re.search(pattern, brief)
        if match:
            return match.group(1).strip("，,。. ")
    return "NOVA"

def infer_industry(brief: str, explicit: str | None) -> str:
    if explicit:
        return explicit.strip()
    for key in INDUSTRY_HUE:
        if key.lower() in brief.lower():
            return key
    return "design"

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True, help="One sentence with brand name, category and desired feeling")
    p.add_argument("--name")
    p.add_argument("--industry")
    p.add_argument("--style", choices=list(STYLE), default="editorial")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Output directory exists; use a new directory to preserve version history.")
    name = infer_name(a.brief, a.name)
    industry = infer_industry(a.brief, a.industry)
    style = STYLE[a.style]
    hue = INDUSTRY_HUE.get(industry, INDUSTRY_HUE.get(industry.lower(), 264))
    base = hsl_hex(hue, style["sat"], style["light"])
    accent = hsl_hex(hue + 28, min(0.9, style["sat"] + 0.12), 0.52)
    ink = hsl_hex(hue, 0.12, 0.12)
    surface = hsl_hex(hue + 6, 0.18, 0.96)
    signal = hsl_hex((hue + 170) % 360, 0.58, 0.46)
    # Accent normally carries reversed white text; darken until it reaches 4.5:1.
    accent_lightness = 0.52
    while contrast(surface, accent) < 4.5 and accent_lightness > 0.24:
        accent_lightness -= 0.02
        accent = hsl_hex(hue + 28, min(0.9, style["sat"] + 0.12), accent_lightness)
    if contrast(ink, base) < 4.5:
        ink = hsl_hex(hue, 0.1, 0.08)
    palette = [
        {"role": "Ink", "name": "墨色", "hex": ink, "use": "正文、主标、深色底"},
        {"role": "Primary", "name": "品牌主色", "hex": base, "use": "大面积识别与包装底色"},
        {"role": "Surface", "name": "纸感底色", "hex": surface, "use": "留白、卡片与网页背景"},
        {"role": "Accent", "name": "强调色", "hex": accent, "use": "按钮、包装边油与少量焦点；承载反白字"},
        {"role": "Signal", "name": "功能色", "hex": signal, "use": "链接、状态与数据提示"},
    ]
    for item in palette:
        item["contrast_on_surface"] = round(contrast(item["hex"], surface), 2)
    grid = {"unit": 8, "columns": 8, "clear_space": "1x symbol height",
            "min_digital_px": 24, "min_print_mm": 18,
            "wordmark_cap_height": 0.34, "lockup_gap": "0.5x symbol width"}
    mark_prompt = f"""Create a premium brand identity symbol presentation for the name "{name}" in the {industry} sector.
STYLE: {style['label']}. {style['rule']}. Palette: primary {base}, accent {accent}, ink {ink}, paper {surface}.
CENTRE one original abstract geometric monogram inspired by the brand positioning in "{a.brief}". The symbol must be simple, ownable, balanced on an 8-column grid, and work in one colour.
Present it embossed/debossed on a thick warm-white paper card with one small blind-embossed symbol and generous clear space. Real directional studio light, paper fibre, subtle shadow. NO readable words, NO letters of the alphabet as the main mark, NO existing logos, NO gradients, NO 3D toy look, NO mockup UI, NO watermark. Photorealistic art-direction photograph, square 1:1, one object, editorial.
"""
    packaging_prompt = f"""Create a photorealistic minimal brand packaging system for "{name}" ({industry}).
Use the colour system primary {base}, accent {accent}, paper {surface}, ink {ink}. Show one rigid box, one paper bag and one small product carton on a seamless studio table, arranged as a restrained editorial still life.
Identity may appear only as a small abstract embossed monogram. NO legible brand name, NO fake typography, NO labels with words, NO barcodes, NO logos from real companies. Match the {style['label']} direction: {style['rule']}. Soft directional daylight, tactile uncoated paper, accurate shadows, premium but not luxurious cliché. Square 1:1, one coherent set.
"""
    stationery_prompt = f"""Create a photorealistic stationery and business-card mockup for the brand "{name}".
Show three thick cotton business cards and one A5 letterhead arranged on a warm grey stone surface. Use {ink} ink, {base} edge paint and {surface} paper. One card shows only an abstract blind-embossed monogram; the rest remain blank or have tiny abstract marks. NO readable text, NO fake names, NO phone numbers, NO QR codes, NO real logos.
Top-down editorial composition with raking daylight, visible paper texture, precise geometry, generous negative space. Square 1:1.
"""
    jobs = [
        {"id": "identity-mark", "label": "标识符号 / 纸感主视觉", "kind": "logo", "prompt": mark_prompt,
         "output": "identity-mark.png", "state": "planned", "visual_review": None},
        {"id": "packaging-system", "label": "包装系统 / 静物样机", "kind": "packaging", "prompt": packaging_prompt,
         "output": "packaging-system.png", "state": "planned", "visual_review": None},
        {"id": "stationery", "label": "名片与信纸 / 办公物料", "kind": "stationery", "prompt": stationery_prompt,
         "output": "stationery.png", "state": "planned", "visual_review": None},
    ]
    plan = {"schema_version": 1, "discipline": "brand-vi-system", "brief": a.brief.strip(),
            "brand": {"name": name, "industry": industry, "style": a.style,
                      "style_label": style["label"], "positioning": a.brief.strip()},
            "palette": palette, "typography": {"chinese": style["cn"], "english": style["en"],
                                                "display_tracking": "0.02em", "body_line_height": 1.7},
            "logo_grid": grid, "ratio": "1:1", "reference_images": [], "jobs": jobs}
    a.out.mkdir(parents=True)
    (a.out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text("\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs), encoding="utf-8")
    print(json.dumps({"plan": str((a.out / "plan.json").resolve()), "brand": name,
                      "industry": industry, "style": a.style, "palette": [x["hex"] for x in palette],
                      "jobs": len(jobs)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
