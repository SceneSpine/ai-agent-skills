#!/usr/bin/env python3
"""Compile an agent-read garment and a natural language brief into role-aware photo jobs."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

MARKETS = {
    'western': ('欧美 · Editorial', 'International western-market editorial casting, adult fictional model age 28, warm stone studio, confident relaxed posture, understated charcoal separates.'),
    'japan-korea': ('日韩 · Soft Studio', 'Japanese/Korean-market minimalist catalog styling, adult fictional model age 28, airy warm grey studio, natural makeup and relaxed posture.'),
    'chinese': ('国风 · Modern Atelier', 'Contemporary Chinese-market fashion editorial, adult fictional model age 28, warm grey studio with restrained ink-black architectural accents. Keep the garment construction unchanged; do not add traditional embroidery or frog buttons.'),
}
SHOTS = {
    'front': 'Front-facing head-to-mid-thigh commercial portrait. Both sleeves, hem, closure and pockets fully visible; hands relaxed clear of garment details.',
    'detail': 'Front three-quarter mid-torso close-up showing lapels, closure and fabric, hands outside frame. Do not invent unseen interior or rear details.',
    'back': 'Rear view using the supplied back garment reference. Preserve the documented back seam and vent; do not extrapolate construction from a front-only image.',
}

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def save(path, data):
    temp=path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    temp.replace(path)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brief', required=True)
    p.add_argument('--garment', required=True, type=Path)
    p.add_argument('--lock', required=True, help='Visible facts read from the image by the agent; not invented material composition')
    p.add_argument('--styling', default='Understated neutral separates; no extra accessories', help='Agent-extracted styling for ONE person; never repeat batch counts/market lists here')
    p.add_argument('--kind', choices=['apparel','shoes','bag'], default='apparel')
    p.add_argument('--model-ref', type=Path)
    p.add_argument('--back-ref', type=Path)
    p.add_argument('--markets', nargs='+', choices=list(MARKETS), default=list(MARKETS))
    p.add_argument('--shots', nargs='+', choices=list(SHOTS), default=['front'])
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory to preserve task history.')
    if not a.lock.strip() or not a.brief.strip():
        p.error('Brief and visible feature lock cannot be empty.')
    if 'back' in a.shots and not a.back_ref:
        p.error('Back view requires --back-ref; do not invent unseen construction.')
    refs = [{'role':'garment','path':str(a.garment.expanduser().resolve())}]
    for role, path in [('model',a.model_ref), ('garment-back',a.back_ref)]:
        if path: refs.append({'role':role,'path':str(path.expanduser().resolve())})
    for ref in refs:
        path=Path(ref['path'])
        if not path.is_file() or path.suffix.lower() not in ('.png','.jpg','.jpeg'):
            p.error(f"Missing/unsupported image: {path}")
        ref['sha256']=digest(path)
    a.out.mkdir(parents=True)
    jobs=[]
    for market in dict.fromkeys(a.markets):
        for shot in dict.fromkeys(a.shots):
            roles='; '.join(f"Image {i+1}: {r['role']}" for i,r in enumerate(refs))
            framing=SHOTS[shot]
            if a.kind=='shoes':
                framing='Full-body commercial portrait including both feet and complete shoes, neutral standing pose, no crossed legs; shoe shape, sole, fasteners and visible logos must match reference.'
            elif a.kind=='bag':
                framing='Head-to-mid-thigh commercial portrait carrying the bag at waist height, straps, handles, closures and whole bag unobstructed; realistic attachment and scale.'
            identity=('Keep the SAME adult person, face, hair, skin tone and body proportions from the model reference across all market stylings; styling changes do not change ethnicity.' if a.model_ref else 'Create an original fictional adult model; the garment reference is not a face or identity reference. Different market jobs may use different models.')
            prompt=f'''Create ONE photorealistic commercial virtual try-on image of EXACTLY ONE ADULT PERSON, centered alone, vertical 3:4, no collage, no triptych, no multiple models. Reference roles: {roles}.
Styling for this single photograph: {a.styling}
Garment identity lock (highest priority): {a.lock}
{MARKETS[market][1]}
{identity}
{framing}
Preserve exact visible color, pattern scale and orientation, silhouette, neckline, pockets, buttons, fasteners, strap geometry and texture from the garment reference. Preserve skin texture and plausible anatomy. Fit the existing product naturally, without redesigning it. Do not infer fabric composition, size, dimensions or body-shaping effects. No added logos, text, watermarks, jewelry covering product, duplicate limbs or extra fingers. Only one person and one outfit may appear. Render this one market job only, not a multi-market comparison. Render the image only.'''
            jobs.append({'id':f'{market}-{shot}', 'market':market,'label':MARKETS[market][0], 'shot':shot,'prompt':prompt,'output':f'{market}-{shot}.png','state':'planned','visual_review':None})
    plan={'schema_version':1,'brief':a.brief,'kind':a.kind,'feature_lock':a.lock,'styling':a.styling,'ratio':'3:4','reference_images':refs,'identity_mode':'fixed-person' if a.model_ref else 'fictional-casting','jobs':jobs}
    save(a.out/'plan.json',plan)
    (a.out/'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs),encoding='utf-8')
    print(json.dumps({'plan':str((a.out/'plan.json').resolve()),'jobs':len(jobs),'ratio':'3:4'},ensure_ascii=False))
if __name__=='__main__': main()
