#!/usr/bin/env python3
"""Plan three appetite-led food shots from a phone photo and one sentence."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

PROFILES = {
    "noodles": {"label": "面食", "cue": "steam rising, glossy sauce clinging to strands, fresh scallion, slight pull with chopsticks",
                "garnish": "thin scallion, chili oil droplets, sesame; no inedible plastic decorations",
                "angle": "three-quarter 35-degree hero angle"},
    "rice": {"label": "饭类", "cue": "separated grains, glossy sauce, steam, crisp topping contrast",
             "garnish": "fresh herbs, pickles on the side, sesame; keep rice texture visible",
             "angle": "45-degree hero angle with the bowl rim fully readable"},
    "bbq": {"label": "烧烤/肉类", "cue": "charred edges, caramelised glaze, juicy cross-section, smoke wisps",
            "garnish": "grilled citrus, rosemary, flaky salt; avoid raw meat look",
            "angle": "low three-quarter angle emphasising height and crust"},
    "dumplings": {"label": "点心", "cue": "translucent skin, pleat detail, steam, dipping sauce sheen",
                  "garnish": "black vinegar, chili threads, sesame; no artificial plastic steam",
                  "angle": "close three-quarter with one dumpling lifted"},
    "dessert": {"label": "甜品", "cue": "clean layers, creamy texture, crisp crumb, controlled gloss",
                "garnish": "fresh fruit, cocoa nibs, edible flower; keep portions realistic",
                "angle": "eye-level 15-degree angle with clean layer visibility"},
    "drink": {"label": "饮品", "cue": "condensation, ice clarity, layered pour, fresh ingredient",
              "garnish": "fruit slice, mint, measured syrup; no fake plastic ice",
              "angle": "eye-level with hero glass and clean negative space"},
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def infer(brief: str, explicit: str | None) -> str:
    if explicit:
        return explicit
    text = brief.lower()
    keys = {"面": "noodles", "粉": "noodles", "饭": "rice", "盖饭": "rice", "烤": "bbq", "肉": "bbq",
            "饺": "dumplings", "包": "dumplings", "点": "dumplings", "甜": "dessert", "蛋糕": "dessert",
            "饮": "drink", "茶": "drink", "咖啡": "drink"}
    for word, kind in keys.items():
        if word in text:
            return kind
    return "noodles"

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True)
    p.add_argument("--photo", required=True, type=Path)
    p.add_argument("--dish", help="Exact dish name used on the menu")
    p.add_argument("--category", choices=list(PROFILES))
    p.add_argument("--price", default="¥32")
    p.add_argument("--platform", choices=["meituan", "eleme", "douyin", "menu"], default="meituan")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Output directory exists; use a new run directory.")
    photo = a.photo.expanduser().resolve()
    if not photo.is_file() or photo.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("Provide a PNG/JPEG phone photo.")
    kind = infer(a.brief, a.category)
    profile = PROFILES[kind]
    dish = (a.dish or a.brief.split("，")[0].split(",")[0].strip() or profile["label"] + "招牌").strip()
    base = f"""Use the supplied casual phone photo as the factual dish reference. Keep the SAME food: same ingredients, portion, bowl/plate shape, toppings and visible sauce. Do not invent extra meat, seafood or expensive ingredients. Rephotograph it as a commercial food photograph for a Chinese restaurant menu.
Appetite cues: {profile['cue']}. Garnish: {profile['garnish']}.
Lighting: large softbox from the upper left, warm white 4800–5200K, subtle edge light, controlled specular highlights, deep but readable shadows, no flat phone flash.
Background: restrained dark warm stone for the hero, clean warm off-white for delivery. Realistic ceramic/steel surfaces, no plastic-looking food, no oversaturation, no glowing particles, no text, no logo, no hands, no people.
"""
    jobs = [
        {"id": "hero-dish", "label": "菜单主视觉", "shot": "hero", "prompt": base +
         f"Composition: {profile['angle']}, whole dish fully visible with breathing room for price/name typography. Square 1:1, single dish. Editorial food photography, high appetite, believable steam only if hot. Render image only.",
         "output": "hero-dish.png", "state": "planned", "visual_review": None},
        {"id": "delivery-thumb", "label": "外卖列表缩略图", "shot": "delivery", "prompt": base +
         "Composition: near top-down 70-degree angle, dish fills 78–84% of frame, key ingredients clustered in the centre so it remains readable at 160px. Warm off-white seamless background, bright and clean, no props crowding the edge. Square 1:1. Render image only.",
         "output": "delivery-thumb.png", "state": "planned", "visual_review": None},
        {"id": "texture-detail", "label": "质感细节图", "shot": "detail", "prompt": base +
         f"Composition: macro close-up of the most appetising texture and one visible ingredient, shallow depth of field, steam or glaze detail, {profile['angle']}. Keep the bowl/plate recognisable at the edge. Square 1:1. No hands, no text. Render image only.",
         "output": "texture-detail.png", "state": "planned", "visual_review": None},
    ]
    plan = {"schema_version": 1, "discipline": "food-appetite-system", "brief": a.brief.strip(),
            "dish": dish, "category": kind, "category_label": profile["label"], "price": a.price,
            "platform": a.platform, "ratio": "1:1", "reference_images": [
                {"role": "dish-reference", "path": str(photo), "sha256": digest(photo)}],
            "jobs": jobs,
            "menu_spec": {"safe_margin_pct": 8, "thumb_text_min_px": 28, "price_weight": 700,
                          "max_price_badges": 1, "allergen_note": "以门店实际配料为准"}}
    a.out.mkdir(parents=True)
    (a.out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text("\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs), encoding="utf-8")
    print(json.dumps({"plan": str((a.out / "plan.json").resolve()), "dish": dish, "category": kind,
                      "jobs": len(jobs), "paid_image_cap": 3}, ensure_ascii=False))

if __name__ == "__main__":
    main()
