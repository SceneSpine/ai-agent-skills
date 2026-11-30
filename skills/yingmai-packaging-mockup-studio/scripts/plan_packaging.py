#!/usr/bin/env python3
"""Calculate a folding-carton structure and compile two photoreal mockup jobs."""
from __future__ import annotations
import argparse, hashlib, json, math, re
from pathlib import Path

STRUCTURES = {
    'tuck-end': {'label': '插舌折叠纸盒', 'panels': ['back', 'side', 'front', 'side'], 'glue': 12, 'flap': 18},
    'sleeve': {'label': '套筒盒', 'panels': ['back', 'side', 'front', 'side'], 'glue': 10, 'flap': 12},
    'rigid': {'label': '磁扣礼盒（概念）', 'panels': ['lid-top', 'lid-side', 'lid-front', 'lid-side', 'base-top', 'base-side', 'base-front', 'base-side'], 'glue': 15, 'flap': 20},
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def triplet(value: str) -> tuple[float, float, float]:
    nums = re.findall(r'\d+(?:\.\d+)?', value)
    if len(nums) != 3:
        raise ValueError('Dimensions must be LxWxH in mm, e.g. 55x55x170.')
    dims = tuple(float(x) for x in nums)
    if any(x < 8 or x > 900 for x in dims):
        raise ValueError('Each dimension must be between 8 and 900 mm.')
    return dims

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brief', required=True)
    p.add_argument('--category', default='skincare')
    p.add_argument('--structure', choices=list(STRUCTURES), default='tuck-end')
    p.add_argument('--product', required=True)
    p.add_argument('--inner', required=True, help='Content inner envelope LxWxH mm')
    p.add_argument('--board', type=float, default=0.45, help='Board thickness mm')
    p.add_argument('--clearance', type=float, default=1.5, help='Per-side clearance mm')
    p.add_argument('--material', default='350g coated board, matte lamination')
    p.add_argument('--finish', default='one foil accent, no plastic')
    p.add_argument('--palette', default='#e9e2d4,#a88a5c,#20221f')
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory.')
    if a.board <= 0 or a.board > 3:
        p.error('Board thickness must be 0–3 mm.')
    if a.clearance < 0 or a.clearance > 10:
        p.error('Clearance must be 0–10 mm.')
    length, width, height = triplet(a.inner)
    inner = {'L': length, 'W': width, 'H': height}
    outer = {k: round(v + 2 * a.clearance + 2 * a.board, 2) for k, v in inner.items()}
    spec = STRUCTURES[a.structure]
    bleed, safe = 3.0, 5.0
    glue, flap = spec['glue'], spec['flap']
    if a.structure == 'rigid':
        # Two-piece rigid concept uses the lid footprint plus wrapped depth.
        body_w = outer['L'] + 2 * a.board
        body_d = outer['W'] + 2 * a.board
        canvas_w = 2 * body_w + 2 * body_d + glue + 2 * bleed
        canvas_h = outer['H'] + 2 * flap + 2 * bleed
    else:
        canvas_w = 2 * outer['L'] + 2 * outer['W'] + glue + 2 * bleed
        canvas_h = outer['H'] + 2 * flap + 2 * bleed
    if canvas_w > 1800 or canvas_h > 1800:
        p.error('Dieline canvas exceeds 1800 mm; split into a multi-piece structure.')
    x = bleed + glue
    panels = []
    widths = {'back': outer['L'], 'front': outer['L'], 'side': outer['W'],
              'lid-top': body_w if a.structure == 'rigid' else outer['L'],
              'base-top': body_w if a.structure == 'rigid' else outer['L'],
              'lid-side': body_d if a.structure == 'rigid' else outer['W'],
              'base-side': body_d if a.structure == 'rigid' else outer['W']}
    for index, name in enumerate(spec['panels']):
        w = widths[name]
        panels.append({'index': index + 1, 'name': name, 'x': round(x, 2), 'y': round(bleed + flap, 2),
                       'w': round(w, 2), 'h': round(outer['H'], 2)})
        x += w
    palette = [v.strip() for v in a.palette.split(',')]
    if len(palette) < 2 or any(not re.fullmatch(r'#[0-9a-fA-F]{6}', v) for v in palette):
        p.error('Palette needs at least two #RRGGBB colors.')
    a.out.mkdir(parents=True)
    structure = {'schema_version': 1, 'unit': 'mm', 'structure': a.structure, 'structure_label': spec['label'],
                 'category': a.category, 'product': a.product, 'brief': a.brief,
                 'inner_mm': inner, 'outer_mm': outer, 'board_mm': a.board, 'clearance_mm': a.clearance,
                 'bleed_mm': bleed, 'safe_mm': safe, 'glue_mm': glue, 'flap_mm': flap,
                 'canvas_mm': {'W': round(canvas_w, 2), 'H': round(canvas_h, 2)},
                 'panels': panels, 'material': a.material, 'finish': a.finish, 'palette': palette,
                 'warnings': ['Concept dieline only; printer must verify stock grain, crease compensation, tooling and transport tests.',
                              'Text and barcode are intentionally excluded from the generated imagery.']}
    save(a.out / 'structure.json', structure)
    art = (f'{a.material}, {a.finish}, palette {", ".join(palette)}. Product: {a.product}. Brief: {a.brief}. '
           f'Box outer proportions roughly {outer["L"]}:{outer["W"]}:{outer["H"]} mm ({spec["label"]}). ')
    base = (f'{art} Photoreal premium packaging mockup, real paper fibre and print texture, believable contact shadow, '
            f'editorial product photography, 85mm lens, soft controlled studio light. Blank label areas only: no readable text, '
            f'no letters, no numbers, no barcode, no logo, no watermark, no extra boxes, no collage.')
    jobs = [
        {'id': 'hero', 'kind': 'hero', 'label': '陈列主视觉', 'ratio': '3:4',
         'output': 'mockup-hero.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} One closed carton standing upright on a warm stone plinth, three-quarter front view, '
                    f'full package visible with correct tall proportion, subtle foil accent, clean background with negative space above.')},
        {'id': 'detail', 'kind': 'detail', 'label': '开盒/材质细节', 'ratio': '3:4',
         'output': 'mockup-detail.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} Close editorial detail of the same carton opened slightly, showing folded paper thickness, '
                    f'crease quality and inner tray; the product silhouette may be suggested but no readable label. '
                    f'Macro texture, shallow depth of field, warm neutral palette.')},
    ]
    plan = {'schema_version': 1, 'structure': structure, 'jobs': jobs, 'paid_image_cap': 3,
            'deliverable_note': 'Dieline is a structural concept; mockups are visualisations, not dimensional evidence.'}
    save(a.out / 'plan.json', plan)
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs) + '\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'inner_mm': inner, 'outer_mm': outer,
                      'dieline_mm': structure['canvas_mm'], 'panels': len(panels), 'jobs': len(jobs)}, ensure_ascii=False))

if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
