#!/usr/bin/env python3
"""Audit 1280x720 renders, overlay length, contrast, claims and visual review."""
from __future__ import annotations
import argparse, json, re, struct
from pathlib import Path
from plan_thumbnail import digest, save

CHECKS = ['legibility', 'hierarchy', 'claim-safe', 'emotion']

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n') or len(b) < 33:
        raise ValueError('Thumbnail audit requires PNG.')
    return struct.unpack('>II', b[16:24])

def luminance(hex_color: str) -> float:
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    vals = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]

def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

def visible_chars(text: str) -> int:
    return len(re.sub(r'\s+', '', text))

def load_renders(run: Path) -> list:
    path = run / 'renders.json'
    return json.loads(path.read_text()) if path.is_file() else []

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--review-render')
    p.add_argument('--verdict', choices=['pass', 'fail'])
    p.add_argument('--notes')
    p.add_argument('--checks', nargs='+', choices=CHECKS)
    p.add_argument('--copy', type=Path)
    p.add_argument('--render-dir', type=Path)
    p.add_argument('--allow-unreviewed', action='store_true')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    run = a.plan.parent
    render_dir = a.render_dir or run
    renders = load_renders(render_dir)
    if a.review_render:
        match = next((r for r in renders if r['id'] == a.review_render), None)
        if not match or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs an existing render, verdict, notes and all four checks.')
        image = render_dir / match['file']
        dimensions(image)
        match['review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                           'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        (render_dir / 'renders.json').write_text(json.dumps(renders, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    errors, warnings, pending, background_rows = [], [], [], []
    submitted = 0
    for job in plan['backgrounds']:
        row = {'job': job['id'], 'state': job['state']}
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Background not completed')
            image = run / job['output']
            w, h = dimensions(image)
            row['size'] = [w, h]
            if abs(w / h - 16 / 9) > 0.04 or min(w, h) < 560:
                raise ValueError('Background must be 16:9 and at least 560 px high')
            if job.get('sha256') != digest(image):
                raise ValueError('Background changed after generation')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing background receipt')
            submitted += 1
        except (ValueError, OSError) as exc:
            errors.append(f"{job['id']}: {exc}")
        background_rows.append(row)
    for concept in plan['concepts']:
        n = visible_chars(concept['overlay'])
        if n < 3 or n > 10:
            errors.append(f"{concept['id']}: overlay has {n} visible chars, need 3–10")
        lines = concept['overlay'].splitlines()
        if any(visible_chars(x) > 6 for x in lines):
            errors.append(f"{concept['id']}: a line exceeds 6 Chinese-character widths")
        if concept['ctr']['total'] < 70:
            warnings.append(f"{concept['id']}: heuristic CTR score {concept['ctr']['total']} is low")
        if concept['background'] not in {x['id'] for x in plan['backgrounds']}:
            errors.append(f"{concept['id']}: references unknown background")
        if any(term in concept['overlay'] for term in ('保证', '100%', '稳赚', '暴涨', '第一')):
            errors.append(f"{concept['id']}: unsupported overlay claim")
    if not plan.get('claims', {}).get('verified'):
        warnings.append('Concrete claim was not found in the source brief; verify numbers before publishing.')
    if len(renders) != 3:
        errors.append(f'Expected 3 final renders, found {len(renders)}')
    seen = set()
    for render in renders:
        try:
            image = render_dir / render['file']
            w, h = dimensions(image)
            if (w, h) != (1280, 720):
                raise ValueError(f'Render is {w}x{h}, need exactly 1280x720')
            if image.stat().st_size >= 2 * 1024 * 1024:
                raise ValueError('Render exceeds 2 MB')
            sha = digest(image)
            if sha in seen:
                raise ValueError('Duplicate render')
            seen.add(sha)
            if render.get('sha256') != sha:
                raise ValueError('Render changed after manifest')
            if render.get('safe_margin', 0) < 64:
                raise ValueError('Safe margin below 64 px')
            ratio = contrast('#F8F5EC', '#101214')
            if ratio < 4.5:
                raise ValueError('Main text contrast below 4.5:1')
            review = render.get('review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == sha
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(render['id'])
        except (ValueError, OSError, KeyError) as exc:
            errors.append(str(exc))
    if a.copy:
        text = a.copy.read_text()
        for term in ('保证爆款', '必上热门', '全网第一', '100%有效', '稳赚'):
            if term in text:
                errors.append('Unsupported claim: ' + term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'warnings': warnings,
              'backgrounds': background_rows, 'renders': len(renders),
              'cost_note': f'{submitted} paid background(s) in plan; icon and evidence tracked separately',
              'limits': 'Automated checks verify exact pixels, safe margin, copy length and claims. Actual mobile legibility and emotional impact need visual review.'}
    save(run / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
