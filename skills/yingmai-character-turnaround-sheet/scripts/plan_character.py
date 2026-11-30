#!/usr/bin/env python3
"""Compile a natural-language character brief into a two-image turnaround plan."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

PROPORTIONS = {
    'heroic': ('8 头身英雄比例', 'eight-head heroic proportions, long legs, broad readable shoulders'),
    'stylized': ('6.5 头身风格化比例', 'six-and-a-half-head stylized proportions, appealing rounded shapes'),
    'chibi': ('3 头身潮玩比例', 'three-head designer-toy proportions, oversized head, compact body'),
}
EXPRESSIONS = [
    ('neutral', 'calm neutral, relaxed brows, closed mouth'),
    ('happy', 'warm genuine smile, cheeks lifted, eyes slightly narrowed'),
    ('surprised', 'raised inner brows, widened eyes, small open mouth'),
    ('determined', 'lowered brows, focused eyes, firm closed mouth'),
    ('shy', 'soft averted gaze, slight blush, small closed smile'),
    ('curious', 'one brow lifted, head tilted five degrees, bright attentive eyes'),
]

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brief', required=True)
    p.add_argument('--lock', default='', help='Visible signature features read from the brief/reference')
    p.add_argument('--style', default='premium stylized animation concept art, clean shape language, soft painterly rendering')
    p.add_argument('--palette', default='one dominant color, one secondary color, one warm accent')
    p.add_argument('--proportion', choices=list(PROPORTIONS), default='stylized')
    p.add_argument('--ref', type=Path, help='Authorized concept reference image')
    p.add_argument('--shots', nargs='+', choices=['front', 'side', 'back'], default=['front', 'side', 'back'])
    p.add_argument('--expressions', type=int, choices=[4, 6], default=6)
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory to preserve history.')
    if set(a.shots) != {'front', 'side', 'back'}:
        p.error('This production contractor requires front, side and back in one orthographic sheet.')
    refs = []
    if a.ref:
        ref = a.ref.expanduser().resolve()
        if not ref.is_file() or ref.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
            p.error('Reference must be a real PNG/JPEG file.')
        refs.append({'role': 'authorized-character-reference', 'path': str(ref), 'sha256': digest(ref)})
    lock = a.lock.strip() or 'Use only the features explicitly stated in the brief; do not add unrequested signature accessories'
    pname, pdesc = PROPORTIONS[a.proportion]
    expressions = EXPRESSIONS[:a.expressions]
    a.out.mkdir(parents=True)
    base = (f'Same original fictional character in every panel. Character brief: {a.brief}. '
            f'Signature design lock: {lock}. Palette: {a.palette}. Proportion: {pdesc}. '
            f'Art direction: {a.style}. Neutral warm-grey seamless studio, large softbox from camera left, '
            f'subtle contact shadow, no environment, no text, no logo, no watermark, no border. '
            f'Preserve exact face design, hair, ears/horns/tail, garment layers, asymmetry and accessories.')
    rows = '; '.join(f'{i+1}. {name}: {desc}' for i, (name, desc) in enumerate(expressions))
    jobs = [
        {'id': 'turnaround', 'kind': 'turnaround', 'label': '正 · 侧 · 背三视图', 'ratio': '4:3',
         'output': 'turnaround-three-view.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'Create ONE clean character turnaround sheet divided into exactly THREE equal vertical panels, '
                    f'with exactly ONE full-body character per panel and no other figures. {base} '
                    f'Panel order left to right: (1) strict orthographic front view in relaxed A-pose; '
                    f'(2) strict orthographic left side profile with nose and toes pointing left; '
                    f'(3) strict orthographic rear view showing the back construction. '
                    f'All three panels share the same scale, eye line, shoulder line, waist line and knee line. '
                    f'Full body head to sole inside each panel, generous margin. Camera orthographic, no perspective. '
                    f'No annotation text, ruler, logo or UI.')},
        {'id': 'expressions', 'kind': 'expression', 'label': '六表情设定', 'ratio': '4:3',
         'output': 'expressions-six-grid.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'Create ONE expression sheet of the SAME character, a clean 3-column by 2-row grid, '
                    f'exactly six head-and-shoulders portraits, no extra cells and no other figures. {base} '
                    f'Expression order left-to-right, top-to-bottom: {rows}. '
                    f'Identity, face structure, hairline, ears, clothing collar, color and light direction must not change between cells. '
                    f'No labels, captions, text or watermark.')},
    ]
    plan = {'schema_version': 1, 'brief': a.brief, 'style': a.style, 'palette': a.palette,
            'proportion': a.proportion, 'proportion_label': pname, 'design_lock': lock,
            'reference_images': refs, 'jobs': jobs,
            'assumptions': ['No dimensions, manufacturing tolerances or rigging claims are made.',
                            'Unseen rear details are a design proposal unless supplied by the user.']}
    save(a.out / 'plan.json', plan)
    bible = {'name': a.brief[:40], 'role': 'original character concept', 'proportion': pname,
             'silhouette_lock': lock, 'palette': a.palette,
             'turnaround': ['front', 'side', 'back'], 'expressions': [x[0] for x in expressions],
             'red_lines': ['Do not change face identity between views', 'Do not add text directly into generated art',
                           'Do not claim manufacturing readiness']}
    save(a.out / 'ip-bible.json', bible)
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs) + '\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'jobs': len(jobs),
                      'paid_images_planned': len(jobs), 'expressions': len(expressions)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
