#!/usr/bin/env python3
"""Audit dieline arithmetic, SVG panel geometry, mockup aspect and visual review."""
from __future__ import annotations
import argparse, json, re, struct
from pathlib import Path
import xml.etree.ElementTree as ET
from plan_packaging import digest, save

CHECKS = ['structure', 'material', 'composition', 'artifact']

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n') or len(b) < 33:
        raise ValueError('Mockup audit requires PNG.')
    return struct.unpack('>II', b[16:24])

def close(a: float, b: float, tol: float = 0.02) -> bool:
    return abs(float(a) - float(b)) <= tol

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--review-job')
    p.add_argument('--verdict', choices=['pass', 'fail'])
    p.add_argument('--notes')
    p.add_argument('--checks', nargs='+', choices=CHECKS)
    p.add_argument('--copy', type=Path)
    p.add_argument('--allow-unreviewed', action='store_true')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    run = a.plan.parent
    s = plan['structure']
    if a.review_job:
        matches = [j for j in plan['jobs'] if j['id'] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs a job, verdict, notes and all four checks.')
        job = matches[0]
        image = run / job['output']
        dimensions(image)
        job['visual_review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                                'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        save(a.plan, plan)
    errors, warnings, pending, images = [], [], [], []
    for axis in ('L', 'W', 'H'):
        expected = s['inner_mm'][axis] + 2 * s['clearance_mm'] + 2 * s['board_mm']
        if not close(expected, s['outer_mm'][axis]):
            errors.append(f"Outer {axis} does not equal inner + clearance + board: {s['outer_mm'][axis]} vs {expected}")
    widths = sum(p['w'] for p in s['panels'])
    expected_canvas = (2 * s['outer_mm']['L'] + 2 * s['outer_mm']['W'] + s['glue_mm'] + 2 * s['bleed_mm']
                       if s['structure'] != 'rigid' else s['canvas_mm']['W'])
    if not close(widths + s['glue_mm'] + 2 * s['bleed_mm'], s['canvas_mm']['W']):
        errors.append('Panel widths + glue + bleed do not equal dieline canvas width')
    if s['bleed_mm'] != 3 or s['safe_mm'] != 5:
        errors.append('Bleed must be 3 mm and safe area 5 mm for this contract.')
    if s['structure'] in ('tuck-end', 'sleeve') and len(s['panels']) != 4:
        errors.append('Folding carton needs exactly four body panels.')
    if s['structure'] == 'tuck-end' and (s['glue_mm'] != 12 or s['flap_mm'] != 18):
        errors.append('Tuck-end glue/flap must be 12/18 mm in this template.')
    dieline = run / 'dieline.svg'
    if not dieline.is_file():
        errors.append('Missing dieline.svg; run render_packaging.py --svg-only first')
    else:
        try:
            tree = ET.parse(dieline)
            root = tree.getroot()
            if '{http://www.w3.org/2000/svg}svg' not in root.tag and not root.tag.endswith('svg'):
                errors.append('Dieline is not an SVG document')
            if root.get('data-unit') != 'mm':
                errors.append('Dieline does not declare millimetre units')
            groups = [g for g in root.iter() if g.get('data-panel')]
            if len(groups) != len(s['panels']):
                errors.append(f"Dieline has {len(groups)} panels, JSON has {len(s['panels'])}")
            for index, (g, panel) in enumerate(zip(groups, s['panels'])):
                for attr, key in (('data-x-mm', 'x'), ('data-y-mm', 'y'), ('data-w-mm', 'w'), ('data-h-mm', 'h')):
                    if not close(g.get(attr, -1), panel[key]):
                        errors.append(f"Panel {index + 1} {attr} mismatch")
            fold_group = next((g for g in root.iter() if g.get('id') == 'folds'), None)
            folds = [x for x in (list(fold_group) if fold_group is not None else []) if x.tag.endswith('line')]
            if len(folds) < 3:
                errors.append('Dieline lacks fold lines')
            view_w = float(root.get('width', '0').replace('mm', ''))
            if not close(view_w, s['canvas_mm']['W']):
                errors.append('SVG width does not match structure canvas width')
        except (ET.ParseError, ValueError) as exc:
            errors.append('Dieline SVG parse error: ' + str(exc))
    seen = set()
    for job in plan['jobs']:
        row = {'job': job['id'], 'state': job['state']}
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Mockup not completed')
            image = run / job['output']
            w, h = dimensions(image)
            row['size'] = [w, h]
            if abs(w / h - 0.75) > 0.04:
                raise ValueError(f'Mockup must be 3:4, got {w}x{h}')
            if min(w, h) < 700:
                raise ValueError('Short edge below 700 px')
            sha = digest(image)
            if sha in seen:
                raise ValueError('Duplicate mockup')
            seen.add(sha)
            if job.get('sha256') != sha:
                raise ValueError('Mockup changed after generation')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing generation receipt')
            review = job.get('visual_review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == sha
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(job['id'])
        except (ValueError, OSError) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    if s['structure'] == 'rigid':
        warnings.append('Rigid box concept uses a simplified two-piece panel map; engineer must detail wrap and magnet construction.')
    if a.copy:
        text = a.copy.read_text()
        for term in ('可直接生产', '印厂认证', '100%可回收', '食品级认证', '绝对环保'):
            if term in text:
                errors.append('Unsupported claim: ' + term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'warnings': warnings,
              'images': images, 'panels': len(s['panels']),
              'canvas_mm': s['canvas_mm'], 'concept_only': True,
              'limits': 'Arithmetic and SVG geometry are checked. Production tooling, stock grain and physical fit require a packaging engineer and physical sample.'}
    save(run / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
