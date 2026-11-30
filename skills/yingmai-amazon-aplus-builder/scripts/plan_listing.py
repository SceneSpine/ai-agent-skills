#!/usr/bin/env python3
"""Build a seven-slot Amazon listing plan using only seller-verified claims."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

PLACEHOLDER = "To be confirmed by seller"

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def placeholder_benefits(product: str) -> list[str]:
    return [
        f"VISIBLE FORM: {product}, as shown in the supplied reference.",
        "CAPACITY & DIMENSIONS: To be confirmed by seller.",
        "MATERIAL & FINISH: To be confirmed by seller.",
        "PERFORMANCE: Insulation, leak and fit claims are not asserted without seller test data.",
        "PACKAGE CONTENTS: To be confirmed by seller.",
    ]

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True)
    p.add_argument("--photo", required=True, type=Path)
    p.add_argument("--product", required=True, help="Product name; do not put unverified performance claims here")
    p.add_argument("--brand", required=True)
    p.add_argument("--benefits", nargs="+", help="Seller-verified benefit statements; at least 3 when --seller-verified")
    p.add_argument("--dimensions", help="Seller-verified dimensions")
    p.add_argument("--capacity", help="Seller-verified capacity")
    p.add_argument("--material", help="Seller-verified material")
    p.add_argument("--box-contents", nargs="+", help="Seller-verified package contents")
    p.add_argument("--seller-verified", action="store_true",
                   help="Acknowledge that all supplied benefits/specs/contents are confirmed by the seller")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Output directory exists; use a new run directory.")
    photo = a.photo.expanduser().resolve()
    if not photo.is_file() or photo.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("Provide a PNG/JPEG product photo.")
    product = a.product.strip()
    brand = a.brand.strip()
    if not product or not brand:
        p.error("--product and --brand cannot be empty.")
    withheld = []
    if not a.seller_verified:
        for label, value in (
            ("benefits", a.benefits), ("dimensions", a.dimensions),
            ("capacity", a.capacity), ("material", a.material),
            ("box_contents", a.box_contents),
        ):
            if value:
                withheld.append(label)
        capacity = dimensions = material = PLACEHOLDER
        benefits = placeholder_benefits(product)
        box_contents = ["Product as shown", "Lid as shown", "Package contents to be confirmed"]
        claims_verified = False
    else:
        if not a.benefits or len(a.benefits) < 3:
            p.error("--seller-verified requires at least 3 --benefits supplied by the seller.")
        capacity = (a.capacity or "").strip() or PLACEHOLDER
        dimensions = (a.dimensions or "").strip() or PLACEHOLDER
        material = (a.material or "").strip() or PLACEHOLDER
        benefits = [b.strip() for b in a.benefits if b.strip()]
        if len(benefits) < 3:
            p.error("At least 3 non-empty seller-verified benefits are required.")
        box_contents = [x.strip() for x in (a.box_contents or ["Product as shown"]) if x.strip()]
        claims_verified = True

    title = f"{brand} {product}"
    if capacity != PLACEHOLDER:
        title += f", {capacity}"
    bullets = list(benefits[:3])
    specs = []
    if capacity != PLACEHOLDER:
        specs.append(f"capacity {capacity}")
    if dimensions != PLACEHOLDER:
        specs.append(f"dimensions {dimensions}")
    if material != PLACEHOLDER:
        specs.append(f"material {material}")
    bullets.append(
        "SPECIFICATIONS: " + ("; ".join(specs) if specs else "Capacity, dimensions and material to be confirmed by seller.") + "."
    )
    bullets.append(
        "PACKAGE CONTENTS: " + "; ".join(box_contents) + ("" if claims_verified else " (confirm with supplier before publishing).")
    )
    bullets = bullets[:5]
    description = (
        f"{brand} {product}. "
        + ("Seller-verified benefits: " + "; ".join(benefits[:3]) + ". " if claims_verified else
           "This is a visual draft; only visible facts are asserted. ")
        + "Capacity, dimensions, material, performance and package contents are "
        + ("seller-verified where supplied. " if claims_verified else "marked to be confirmed by the seller. ")
        + "Confirm every specification and policy requirement before publishing."
    )
    aplus_modules = [
        {"type": "brand_story",
         "headline": "Seller-verified details only" if claims_verified else "Visible form. No invented claims.",
         "body": (f"{brand} {product}. " + ("Seller-verified benefits: " + "; ".join(benefits[:3]) + "." if claims_verified else
                  "This draft describes only what the reference shows; capacity, material, performance and package contents are withheld until the seller confirms them."))},
        {"type": "feature_grid",
         "headline": "Seller-verified features" if claims_verified else "What the image actually shows",
         "body": " · ".join(benefits[:4]) if claims_verified else "Visible details only · to-be-confirmed fields are not asserted."},
        {"type": "comparison",
         "headline": "Compare only confirmed facts" if claims_verified else "Add seller-verified facts before publishing",
         "body": "Compare seller-confirmed capacity, dimensions, material and test results. No competitor claims." if claims_verified else
                 "Add only supplier-confirmed specifications and test results. Do not turn a visual observation into a performance claim."},
    ]
    slots = [
        {"slot": 1, "source": "main-white", "kind": "main", "headline": "", "overlay": False,
         "policy": "pure white; product only; no text"},
        {"slot": 2, "source": "lifestyle", "kind": "lifestyle", "headline": "Everyday carry, clearly shown",
         "body": "Shown in a daily setting; product scale and context are illustrative only.",
         "policy": "use context only; no performance claim"},
        {"slot": 3, "source": "detail-macro", "kind": "detail", "headline": "Visible details, up close",
         "body": "Visible finish, lid and carry-loop geometry — no performance claim.",
         "policy": "visible geometry only"},
        {"slot": 4, "source": "main-white", "kind": "dimensions", "headline": "Dimensions to be confirmed",
         "body": "Capacity and dimensions are not asserted. Seller must supply verified measurements before publishing.",
         "policy": "seller to supply measurements"},
        {"slot": 5, "source": "detail-macro", "kind": "benefits", "headline": "Visible details and open questions",
         "policy": "qualified facts only"},
        {"slot": 6, "source": "lifestyle", "kind": "in_use", "headline": "Scale reference only",
         "body": "Shown in a daily setting. Capacity, cup-holder fit and performance are not asserted.",
         "chip": "Scale reference only", "policy": "no fit or performance claim"},
        {"slot": 7, "source": "main-white", "kind": "in_box", "headline": "Packaging to be confirmed",
         "policy": "only visible/verified items"},
    ]
    ready = bool(claims_verified and all(x != PLACEHOLDER for x in (capacity, dimensions, material)))
    plan = {
        "schema_version": 1,
        "discipline": "amazon-listing-seven-slot",
        "brief": a.brief.strip(),
        "product": product,
        "brand": brand,
        "capacity": capacity,
        "dimensions": dimensions,
        "material": material,
        "benefits": benefits,
        "box_contents": box_contents,
        "ratio": "1:1",
        "reference_images": [{"role": "product-reference", "path": str(photo), "sha256": digest(photo)}],
        "jobs": [
            {"id": "main-white", "slot": 1, "label": "Pure-white hero", "output": "main-white.png", "state": "planned", "visual_review": None},
            {"id": "lifestyle", "slot": 2, "label": "Lifestyle", "output": "lifestyle.png", "state": "planned", "visual_review": None},
            {"id": "detail-macro", "slot": 3, "label": "Macro detail", "output": "detail-macro.png", "state": "planned", "visual_review": None},
        ],
        "slots": slots,
        "listing": {
            "title": title[:200],
            "bullets": bullets,
            "description": description,
            "search_terms": [product.lower(), brand.lower(), "amazon listing", "product photo", "ecommerce"],
            "aplus_modules": aplus_modules,
        },
        "image_policy": {
            "main_background": "RGB 255,255,255",
            "product_fill": "82–86%",
            "no_text_on_main": True,
            "max_words_secondary": 80,
            "no_prohibited_claims": True,
        },
        "claims_policy": {
            "seller_verified": claims_verified,
            "ready_for_publication": ready,
            "withheld_unverified_inputs": withheld,
            "placeholder_fields": [x for x, v in (("capacity", capacity), ("dimensions", dimensions), ("material", material)) if v == PLACEHOLDER] + ([] if claims_verified else ["performance", "package_contents"]),
            "rule": "No default capacity, dimensions, material, insulation, leak, cup-holder or package-content claims. Only explicit seller-verified facts may be asserted.",
        },
        "paid_image_cap": 3,
    }
    a.out.mkdir(parents=True)
    (a.out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text(
        "\n\n".join(f"## {j['id']}\n\nGenerate a clean Amazon product reference image. Preserve only visible product identity; do not add text, accessories or unverified features." for j in plan["jobs"]),
        encoding="utf-8",
    )
    (a.out / "listing-copy.md").write_text(
        f"# {brand} {product}\n\n## Title\n{title}\n\n## Bullets\n" +
        "\n".join(f"- {b}" for b in bullets) +
        f"\n\n## Description\n{description}\n\n## Claim status\nSeller verified: {claims_verified}. Ready for publication: {ready}. Withheld inputs: {', '.join(withheld) or 'none'}.\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "plan": str((a.out / "plan.json").resolve()),
        "slots": 7,
        "claims_verified": claims_verified,
        "ready_for_publication": ready,
        "withheld_unverified_inputs": withheld,
        "paid_sources": 3,
        "title_chars": len(title),
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
