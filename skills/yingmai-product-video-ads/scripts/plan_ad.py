#!/usr/bin/env python3
"""Plan a 15-second three-shot product ad, keyframes, voiceover and subtitles."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def srt_time(seconds: float) -> str:
    ms = round(seconds * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True)
    p.add_argument("--photo", nargs="+", required=True, type=Path, help="One to three product photos")
    p.add_argument("--product", default="Everyday Carry Bottle")
    p.add_argument("--offer", default="Designed for commutes, desk days and short trips")
    p.add_argument("--audience", default="busy professionals")
    p.add_argument("--voice", default="warm, confident Mandarin female, 170 wpm")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Output directory exists; use a new run directory.")
    if not 1 <= len(a.photo) <= 3:
        p.error("Provide one to three product photos.")
    refs = []
    for i, path in enumerate(a.photo, 1):
        path = path.expanduser().resolve()
        if not path.is_file() or path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            p.error(f"Invalid photo: {path}")
        refs.append({"role": "product-primary" if i == 1 else f"product-angle-{i}",
                     "path": str(path), "sha256": digest(path)})
    product = a.product.strip()
    lock = (f"Preserve the exact product: {product}. Keep silhouette, lid, carry loop, material, finish, "
            "capacity cues and visible seams. Do not add accessories or change proportions.")
    jobs = [
        {"id": "keyframe-hook", "shot": "hook", "label": "0–3s / Hook keyframe",
         "output": "keyframe-hook.png", "state": "planned", "visual_review": None,
         "prompt": f"""Create a vertical 9:16 commercial video keyframe for the opening hook of a 15-second product ad.
{lock}
Shot: a tight, premium three-quarter close-up of the product on a dark slate plinth, one strong highlight tracing the lid and carry loop, a single water droplet or condensation detail, deep clean background with a narrow warm rim light. The product is the only hero; leave the top 18% clean for a short hook caption that will be added in post. No text, no logo overlay, no hands, no extra products, no watermark. Cinematic, high contrast, believable commercial photography. One 9:16 frame only.
"""},
        {"id": "keyframe-proof", "shot": "proof", "label": "3–9s / Proof keyframe",
         "output": "keyframe-proof.png", "state": "planned", "visual_review": None,
         "prompt": f"""Create a vertical 9:16 commercial video keyframe for the proof section of a 15-second product ad.
{lock}
Shot: a believable in-use moment on a morning commuter desk beside a notebook and window, one adult hand entering from the edge to pick up the product by its carry loop. Show scale and portability, not a new feature. Natural window light, calm premium editorial styling, shallow depth of field, product sharp and unobstructed. No face, no text, no fake labels, no other competing products, no watermark. One 9:16 frame only.
"""},
        {"id": "keyframe-cta", "shot": "cta", "label": "9–15s / CTA keyframe",
         "output": "keyframe-cta.png", "state": "planned", "visual_review": None,
         "prompt": f"""Create a vertical 9:16 commercial video keyframe for the closing CTA of a 15-second product ad.
{lock}
Shot: a clean hero still on a warm off-white seamless set, product centred slightly low, generous negative space in the upper half for a CTA caption and logo added in post. Soft directional studio light, precise reflection, subtle contact shadow, premium but restrained. No text, no badge, no price, no watermark. One 9:16 frame only.
"""},
    ]
    shots = [
        {"id": "hook", "start": 0, "end": 3, "label": "钩子 / Pattern interrupt",
         "visual": "Product macro, condensation detail, rapid push-in",
         "caption": "别让日常补水，变成一件麻烦事。",
         "voiceover": "别让日常补水，变成一件麻烦事。",
         "transition": "whip-pan into proof",
         "video_prompt": f"Animate the supplied keyframe into a 5-second vertical product ad opening. Slow push-in, light sweeps across the lid, one condensation droplet rolls; keep {product} exactly on-model, no morphing, no added text, no new objects. Cinematic, stable product geometry."},
        {"id": "proof", "start": 3, "end": 9, "label": "证明 / Product in use",
         "visual": "Hand lifts by loop, bottle enters backpack side pocket, cut to desk",
         "caption": "提手一拎就走，通勤、办公、短途都顺手。",
         "voiceover": "提手一拎就走，通勤、办公、短途都顺手。",
         "transition": "match-cut on circular lid",
         "video_prompt": f"Animate the supplied keyframe into a 5-second proof shot. A natural adult hand enters, lifts {product} by the carry loop and places it into a backpack side pocket; camera follows smoothly. Preserve product shape and colour, realistic hand anatomy, no extra fingers, no text, no logo change."},
        {"id": "cta", "start": 9, "end": 15, "label": "行动 / Hero + CTA",
         "visual": "Hero orbit, logo-safe top space, end card holds 2 seconds",
         "caption": "把顺手的日常，带在身边。",
         "voiceover": "把顺手的日常，带在身边。",
         "transition": "soft cut to end card",
         "video_prompt": f"Animate the supplied keyframe into a 5-second closing hero. Slow 20-degree orbit around {product}, soft light sweep, then hold a stable end-card composition with upper negative space for typography added in post. No generated words, no price, no badge, no morphing."},
    ]
    total = sum(s["end"] - s["start"] for s in shots)
    if total != 15 or shots[0]["start"] != 0 or shots[-1]["end"] != 15:
        raise SystemExit("Timeline must cover exactly 15 seconds")
    for left, right in zip(shots, shots[1:]):
        if left["end"] != right["start"]:
            raise SystemExit("Timeline has a gap or overlap")
    a.out.mkdir(parents=True)
    plan = {"schema_version": 1, "discipline": "product-ad-three-shot",
            "brief": a.brief.strip(), "product": product, "offer": a.offer,
            "audience": a.audience, "voice": a.voice, "ratio": "9:16",
            "duration_seconds": 15, "reference_images": refs, "jobs": jobs, "shots": shots,
            "paid_image_cap": 3, "video_policy": {
                "status": "NOT_GENERATED",
                "reason": "User budget directive: no video job may be submitted in this production run.",
                "next_step": "Use video_gateway.py video-estimate and video-handoff; a human must authorize and execute the async job."},
            "audio": {"tts_script": " ".join(s["voiceover"] for s in shots),
                      "music": "minimal percussive bed, -22 LUFS under voice, duck 6 dB",
                      "sfx": ["soft whoosh at 3s", "fabric/backpack rustle at 5s", "clean pop at 9s"]}}
    (a.out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (a.out / "prompts.md").write_text("\n\n".join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs), encoding="utf-8")
    srt = "\n".join(f"{i}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['caption']}\n" for i, s in enumerate(shots, 1))
    (a.out / "captions.srt").write_text(srt, encoding="utf-8")
    vtt = "WEBVTT\n\n" + "\n".join(
        f"{srt_time(s['start']).replace(',', '.')} --> {srt_time(s['end']).replace(',', '.')}\n{s['caption']}\n"
        for s in shots)
    (a.out / "captions.vtt").write_text(vtt, encoding="utf-8")
    (a.out / "voiceover.md").write_text(f"# Voiceover\n\nVoice: {a.voice}\n\n" +
                                        "\n".join(f"- {s['start']}–{s['end']}s: {s['voiceover']}" for s in shots) + "\n",
                                        encoding="utf-8")
    print(json.dumps({"plan": str((a.out / "plan.json").resolve()), "duration": total,
                      "shots": len(shots), "keyframes": 3, "video_generated": False}, ensure_ascii=False))

if __name__ == "__main__":
    main()
