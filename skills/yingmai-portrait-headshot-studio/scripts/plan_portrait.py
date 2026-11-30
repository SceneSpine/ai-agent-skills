#!/usr/bin/env python3
"""Plan three identity-locked professional headshots from one authorized selfie."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

LOOKS = {
    "executive": {
        "label": "高管影棚 · Executive",
        "wardrobe": "charcoal tailored blazer over a fine-knit top, no loud pattern",
        "set": "seamless warm-grey studio, soft gradient backdrop",
        "light": "large octabox at 45 degrees, subtle hair light, controlled shadow under the jaw",
        "pose": "shoulders angled 15 degrees, chin level, calm direct gaze, relaxed mouth",
    },
    "editorial": {
        "label": "播客封面 · Editorial",
        "wardrobe": "matte black turtleneck or dark crewneck, minimal jewellery",
        "set": "deep charcoal studio with a single warm practical in the background",
        "light": "low-key side light with a soft rim, rich shadow separation, no crushed black",
        "pose": "slight three-quarter turn, thoughtful gaze just off camera, hands out of frame",
    },
    "approachable": {
        "label": "亲和名片 · Approachable",
        "wardrobe": "light blue or oatmeal shirt, soft unstructured jacket",
        "set": "bright warm office with a softly blurred window and plant",
        "light": "window-driven daylight, soft frontal fill, clean catchlights",
        "pose": "open shoulders, gentle smile, direct eye contact, natural posture",
    },
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True)
    p.add_argument("--photo", required=True, type=Path)
    p.add_argument("--lock", default="")
    p.add_argument("--looks", nargs="+", choices=list(LOOKS), default=list(LOOKS))
    p.add_argument("--consent", required=True, choices=["self", "authorized"],
                   help="Confirm the person is an adult and authorized this use")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Output directory exists; use a new run directory.")
    photo = a.photo.expanduser().resolve()
    if not photo.is_file() or photo.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("Provide a PNG/JPEG selfie or authorized portrait.")
    lock = a.lock.strip() or (
        "Preserve the exact adult person: face shape, eye shape and spacing, nose, mouth, jawline, hairline, "
        "skin tone, age range, facial hair, glasses and visible distinguishing marks. Keep natural skin texture and pores."
    )
    a.out.mkdir(parents=True)
    refs = [{"role": "identity-reference", "path": str(photo), "sha256": digest(photo)}]
    jobs = []
    for look in dict.fromkeys(a.looks):
        spec = LOOKS[look]
        prompt = f"""Create ONE photorealistic professional headshot of the SAME adult person in the supplied identity reference.

IDENTITY LOCK — highest priority: {lock}
Do not beautify, slim, rejuvenate, feminise/masculinise, change ethnicity, lighten skin, enlarge eyes, narrow the nose or alter age. Preserve visible moles, freckles, scars, glasses and facial hair. Keep natural pores and fine lines. The result must read as the same person on a good day, not a different model.

Look: {spec['label']}. Wardrobe: {spec['wardrobe']}. Set: {spec['set']}. Lighting: {spec['light']}. Pose: {spec['pose']}.
Vertical 3:4 head-and-shoulders portrait, eyes in the upper third, whole head and both shoulders visible, sharp focus on the eyes, believable fabric and hair, natural colour. No plastic skin, no face reshaping, no extra fingers/hands, no text, no logo, no watermark, no collage. One person, one image.
"""
        jobs.append({"id": look, "look": look, "label": spec["label"], "prompt": prompt,
                     "output": f"{look}.png", "state": "planned", "visual_review": None})
    plan = {"schema_version": 1, "discipline": "portrait-identity-lock", "brief": a.brief.strip(),
            "identity_lock": lock, "consent": {"basis": a.consent, "adult_confirmed": True,
            "scope": "professional headshot and profile image use", "recorded_by": "agent"},
            "ratio": "3:4", "reference_images": refs, "jobs": jobs, "paid_image_cap": 3}
    (a.out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text("\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs), encoding="utf-8")
    print(json.dumps({"plan": str((a.out / "plan.json").resolve()), "looks": list(dict.fromkeys(a.looks)),
                      "consent": a.consent, "jobs": len(jobs)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
