#!/usr/bin/env python3
"""Turn a room photo and a one-sentence brief into geometry-locked redesign jobs."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

STYLES = {
    "cream": {
        "label": "奶油法式 · Soft Cream",
        "palette": "warm ivory plaster, oat linen, pale oak, muted brass",
        "move": "A low curved linen sofa, a rounded travertine coffee table, sheer curtains, one sculptural floor lamp and restrained ceramic objects.",
        "light": "Soft late-afternoon daylight from the existing window direction, warm 3200K practical lamp, gentle bounced fill, no fake window.",
    },
    "midcentury": {
        "label": "中古现代 · Mid-century",
        "palette": "walnut, cognac leather, warm cream, forest green accent",
        "move": "A slim walnut sideboard, a low leather lounge chair, a sculptural arc lamp, a wool rug with a quiet geometric rhythm and editorial art.",
        "light": "Warm directional window light, deep but open shadows, one practical lamp pool, realistic contact shadows.",
    },
    "wabisabi": {
        "label": "侘寂自然 · Wabi-sabi",
        "palette": "limewash greige, raw linen, smoked oak, stone, charcoal",
        "move": "A low slipcovered sofa, a rough stone plinth table, handmade ceramics, a paper pendant and one asymmetric branch arrangement.",
        "light": "Diffused overcast daylight, soft shadow gradients, no glossy highlights, tactile matte materials.",
    },
    "wood": {
        "label": "原木日式 · Warm Wood",
        "palette": "pale ash, rice paper white, moss green, blackened metal",
        "move": "A low ash sofa, a slatted oak bench, paper-shade lighting, woven storage and a single quiet bonsai.",
        "light": "Even natural daylight, low contrast, warm neutral white balance, accurate wood grain.",
    },
    "japandi": {
        "label": "静奢 Japandi",
        "palette": "chalk, greige, smoked oak, brushed steel, ink",
        "move": "A tailored modular sofa, a monolithic stone table, minimal shelving and one oversized abstract artwork.",
        "light": "Museum-like soft daylight, crisp edge control, subtle floor reflection, calm luxury.",
    },
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True, help="One natural-language remodelling request")
    p.add_argument("--photo", required=True, type=Path, help="Original room/empty-shell photo")
    p.add_argument("--lock", default="", help="Visible architectural facts read from the photo by the agent")
    p.add_argument("--styles", nargs="+", choices=list(STYLES), default=["cream", "midcentury", "wabisabi"])
    p.add_argument("--ratio", choices=["4:3", "16:9", "3:4"], default="4:3")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Output directory exists; choose a new run directory to preserve evidence.")
    photo = a.photo.expanduser().resolve()
    if not photo.is_file() or photo.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("Use a PNG/JPEG room photo; convert WebP first.")
    lock = a.lock.strip() or (
        "Preserve every visible fixed element: ceiling line, wall corners, floor line, all windows and doors, "
        "radiator/column/beam positions, room proportions and the original camera height and lens."
    )
    fixed_terms = ("wall", "window", "door", "ceiling", "floor", "column", "beam", "墙", "窗", "门", "顶", "地", "梁", "柱")
    geometry_hits = sum(1 for term in fixed_terms if term in lock.lower())
    a.out.mkdir(parents=True)
    refs = [{"role": "room-shell", "path": str(photo), "sha256": digest(photo)}]
    jobs = []
    for style in dict.fromkeys(a.styles):
        spec = STYLES[style]
        prompt = f"""Edit the supplied room photograph into ONE photorealistic interior design visualization.

ARCHITECTURAL GEOMETRY LOCK — highest priority: {lock}
Keep the exact camera position, lens, perspective, vanishing points, ceiling height, wall/window/door positions, room width and floor plane. Do not move, add, remove or resize any architectural opening or structural element. Do not invent a different room.

Design direction: {spec['label']}. Palette: {spec['palette']}. Furniture and styling: {spec['move']}.
Lighting: {spec['light']} Match the direction of daylight to the real windows already visible in the source.
Render a believable inhabited interior with correct scale, fabric folds, wood grain, stone texture and contact shadows. Keep outlets, switches, trim and visible defects in their original locations unless explicitly asked to repair them.
No people, no pets, no text, no logo, no watermark, no collage, no split screen, no futuristic render sheen. One room, one viewpoint, one image.
"""
        jobs.append({
            "id": f"{style}-{a.ratio.replace(':','x')}",
            "style": style,
            "label": spec["label"],
            "prompt": prompt,
            "output": f"{style}.png",
            "state": "planned",
            "visual_review": None,
        })
    plan = {
        "schema_version": 1,
        "discipline": "interior-geometry-lock",
        "brief": a.brief.strip(),
        "ratio": a.ratio,
        "geometry_lock": lock,
        "geometry_lock_tokens": geometry_hits,
        "reference_images": refs,
        "jobs": jobs,
    }
    save(a.out / "plan.json", plan)
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs), encoding="utf-8"
    )
    print(json.dumps({"plan": str((a.out / "plan.json").resolve()), "jobs": len(jobs),
                      "styles": [j["style"] for j in jobs], "ratio": a.ratio,
                      "geometry_lock_tokens": geometry_hits}, ensure_ascii=False))

if __name__ == "__main__":
    main()
