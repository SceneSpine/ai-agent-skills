#!/usr/bin/env python3
"""
E-Commerce Product-Identity-Lock Prompt Compiler.
Compiles a product brief JSON into platform-tuned, zero-text, identity-locked prompts
for SceneSpine / Wanxiang / Seedream / Gemini / Web UIs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

CATEGORY_RECIPES: dict[str, dict[str, str]] = {
    "beauty": {
        "scene": "minimalist natural travertine stone podium, dappled morning sunlight through sheer linen curtains, subtle crystal water ripples and dew drops",
        "lighting": "soft side-back rim light, delicate caustic glass reflections, clean ivory and translucent tones, 85mm macro lens f/2.8",
    },
    "electronics": {
        "scene": "sleek minimalist walnut wood and matte slate desk setup, subtle linear warm ambient LED accent strip, blurred modern Scandinavian workspace background",
        "lighting": "commercial studio 3-point rim lighting emphasizing chamfered edges and metallic texture, crisp 50mm distortion-free lens",
    },
    "apparel": {
        "scene": "sunlit Parisian corner cafe terrace or minimalist architectural white stone gallery with natural greenery, effortless editorial lifestyle pose",
        "lighting": "soft golden-hour diffused daylight, authentic fabric drape and weave detail, 85mm portrait lens",
    },
    "food": {
        "scene": "warm solid oak dining table with natural linen cloth, fresh raw ingredients artfully arranged in mid-ground, gentle rising steam or chilled condensation",
        "lighting": "high-CRI warm directional sunlight enhancing appetizing gloss and freshness, shallow depth of field",
    },
    "home": {
        "scene": "bright cream-toned modern living room or sunlit kitchen island with monstera leaf shadows, cozy curated lifestyle atmosphere",
        "lighting": "large floor-to-ceiling window diffused daylight, airy high-key clarity, 35mm architectural perspective",
    },
    "baby_pet": {
        "scene": "soft warm pastel nursery mat or sunlit plush rug, gentle cozy home environment conveying safety and pure softness",
        "lighting": "bright high-key softbox diffused light, zero harsh dark shadows",
    },
    "jewelry": {
        "scene": "sculpted ivory alabaster stone block and subtle dark mirror reflection pedestal, focused editorial beam",
        "lighting": "precision pinpoint specular highlights igniting gemstone fire and metallic luster, 100mm macro sharpness",
    },
    "outdoor": {
        "scene": "crisp morning alpine stream pebbles or pine forest sunlit camping desk, natural dynamic outdoor atmosphere",
        "lighting": "clean natural daylight with soft front fill reflector preserving surface details",
    },
}

IDENTITY_LOCK_CLAUSE = (
    "STRICT PRODUCT IDENTITY LOCK: Preserve the exact geometry, silhouette, proportions, "
    "color accuracy, material reflectance, and existing printed markings of the reference product. "
    "Do NOT distort, redraw logos, or add extra buttons/caps. "
    "Leave clean negative space in the upper 22% and lower 18% for downstream typography overlay. "
    "CRITICAL: NO text, NO Chinese characters, NO watermarks, NO price tags, NO badges inside the generated image."
)


def compile_prompts(brief: dict[str, Any]) -> dict[str, Any]:
    name = brief.get("product_name", "商品")
    category = brief.get("category", "electronics")
    material = brief.get("material", "精细哑光与金属质感")
    angle = brief.get("camera_angle", "eye-level 3/4 commercial product angle")
    recipe = CATEGORY_RECIPES.get(category, CATEGORY_RECIPES["electronics"])

    shots = [
        {
            "shot_id": "01_tmall_hero_bg",
            "platform": "taobao_tmall",
            "ratio": "1:1",
            "template": "main_hero_tmall.html",
            "prompt": (
                f"High-end commercial e-commerce hero photography of {name} ({material}). "
                f"Placed centered-lower on {recipe['scene']}. {recipe['lighting']}. {angle}. "
                f"{IDENTITY_LOCK_CLAUSE}"
            ),
        },
        {
            "shot_id": "02_pdd_ctr_bg",
            "platform": "pinduoduo",
            "ratio": "1:1",
            "template": "main_ctr_pdd.html",
            "prompt": (
                f"High-contrast crisp commercial studio photography of {name} ({material}) "
                f"with vibrant clean studio backdrop, dramatic rim separation light, ultra-sharp focal clarity, "
                f"product positioned slightly right-of-center to reserve left-side selling-point callout space. "
                f"{IDENTITY_LOCK_CLAUSE}"
            ),
        },
        {
            "shot_id": "03_douyin_seed_bg",
            "platform": "douyin_xiaohongshu",
            "ratio": "3:4",
            "template": "cover_seed_douyin.html",
            "prompt": (
                f"Editorial vertical 3:4 lifestyle photography of {name} ({material}) in authentic real-life use, "
                f"{recipe['scene']}, natural filmic warmth, aspirational Xiaohongshu & Douyin magazine aesthetic, "
                f"product framed in middle-right third. {IDENTITY_LOCK_CLAUSE}"
            ),
        },
        {
            "shot_id": "04_amazon_white_main",
            "platform": "amazon",
            "ratio": "1:1",
            "template": "none_pure_white",
            "prompt": (
                f"Pure solid seamless white background RGB(255,255,255) e-commerce catalog packshot of {name} ({material}). "
                f"Product centered occupying 85% of frame, crisp studio softbox lighting, minimal soft contact shadow directly underneath only, "
                f"zero props, zero text, Amazon main image strictly compliant. {IDENTITY_LOCK_CLAUSE}"
            ),
        },
    ]

    return {
        "product_name": name,
        "category": category,
        "shots": shots,
        "video_prompt": (
            f"Slow smooth cinematic dolly-in camera movement around {name}, subtle sunlight shimmer "
            f"gliding across surface texture, natural atmospheric micro-motion, product stays 100% rigid and undistorted."
        ),
    }


def main() -> None:
    p = argparse.ArgumentParser(description="电商锁主体提示词编译器")
    p.add_argument("--brief", required=True, help="商品建档 JSON 文件路径")
    p.add_argument("--out", default=None, help="输出编译后提示词包 JSON 路径")
    args = p.parse_args()

    brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
    compiled = compile_prompts(brief)
    text = json.dumps(compiled, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
