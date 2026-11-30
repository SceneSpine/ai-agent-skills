#!/usr/bin/env python3
"""Audit campaign phases, size matrix, copy limits, pixels and visual review."""
from __future__ import annotations
import argparse, datetime as dt, json, re, struct
from pathlib import Path
from plan_holiday import digest, save

CHECKS = ['hierarchy', 'safe-zone', 'brand-fit', 'artifact']

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n') or len(b) < 33:
        raise ValueError('Holiday audit requires PNG.')
    return struct.unpack('>II', b[16:24])

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--review-render')
    p.add_argument('--verdict', choices=['pass', 'fail'])
    p.add_argument('--notes')
    p.add_argument('--checks', nargs='+', choices=CHECKS)
    p.add_argument('--copy', type=Path)
    p.add_argument('--allow-unreviewed', action='store_true')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    render_dir = a.out
    renders_path = render_dir / 'renders.json'
    renders = json.loads(renders_path.read_text()) if renders_path.is_file() else []
    if a.review_render:
        match = next((r for r in renders if r['id'] == a.review_render), None)
        if not match or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs an existing render, verdict, notes and all four checks.')
        image = render_dir / match['file']
        dimensions(image)
        match['review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                           'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        renders_path.write_text(json.dumps(renders, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    errors, warnings, pending = [], [], []
    campaign = plan['campaign']
    try:
        day = dt.date.fromisoformat(campaign['date'])
        if day.year != campaign['year']:
            errors.append('Campaign date is outside campaign year')
        if campaign.get('date_source') != 'user-confirmed':
            errors.append('Campaign date is not marked user-confirmed')
    except (KeyError, ValueError) as exc:
        errors.append('Invalid campaign date: ' + str(exc))
        day = None
    phases = plan['phases']
    if len(phases) != 3 or [x['id'] for x in phases] != ['warmup', 'peak', 'return']:
        errors.append('Campaign must have warmup/peak/return in order')
    else:
        ranges = [(dt.date.fromisoformat(x['start']), dt.date.fromisoformat(x['end'])) for x in phases]
        if not (ranges[0][0] <= ranges[0][1] < ranges[1][0] <= ranges[1][1] < ranges[2][0] <= ranges[2][1]):
            errors.append('Phase date ranges are not ordered or contiguous')
        if day and ranges[1][1] != day:
            errors.append('Peak phase must end on campaign date')
    calendar = plan['calendar']
    terms = [x for x in calendar if x['type'] == 'solar-term']
    if len(terms) != 24 or len({x['name'] for x in terms}) != 24:
        errors.append('Calendar must contain 24 unique solar terms')
    if len(calendar) < 30:
        errors.append('Calendar has fewer than 30 campaign nodes')
    for item in calendar:
        try:
            if dt.date.fromisoformat(item['date']).year != campaign['year']:
                errors.append(f"Calendar item outside year: {item['name']}")
        except ValueError:
            errors.append(f"Invalid calendar date: {item['name']}")
    sizes = plan['sizes']
    expected = {'feed-3x4': (1080, 1440), 'story-9x16': (1080, 1920), 'banner-16x9': (1920, 1080), 'square-1x1': (1080, 1080)}
    if {s['id'] for s in sizes} != set(expected):
        errors.append('Size matrix must contain all four expected sizes')
    if len(renders) != 4:
        errors.append(f'Expected 4 renders, found {len(renders)}')
    size_map = {s['id']: s for s in sizes}
    seen = set()
    for render in renders:
        try:
            image = render_dir / render['file']
            w, h = dimensions(image)
            expected_size = expected[render['id']]
            if (w, h) != expected_size:
                raise ValueError(f'{render["id"]} is {w}x{h}, need {expected_size}')
            spec = size_map[render['id']]
            if spec['safe'] < 64:
                raise ValueError('Safe margin below 64 px')
            visible = len(re.sub(r'\s+', '', render.get('headline', '')))
            if visible > spec['headline_max']:
                raise ValueError(f"Headline {visible} chars exceeds {spec['headline_max']}")
            cta = len(re.sub(r'\s+', '', render.get('cta', '')))
            if cta > spec['cta_max']:
                raise ValueError(f"CTA {cta} chars exceeds {spec['cta_max']}")
            sha = digest(image)
            if sha in seen:
                raise ValueError('Duplicate render')
            seen.add(sha)
            if render.get('sha256') != sha:
                raise ValueError('Render changed after manifest')
            review = render.get('review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == sha
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(render['id'])
        except (ValueError, OSError, KeyError) as exc:
            errors.append(str(exc))
    for job in plan['backgrounds']:
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Key visual not completed')
            image = a.plan.parent / job['output']
            w, h = dimensions(image)
            if min(w, h) < 700 or abs(w / h - 0.75) > 0.05:
                raise ValueError(f'Key visual must be 3:4 and >=700 px, got {w}x{h}')
            if job.get('sha256') != digest(image):
                raise ValueError('Key visual changed after generation')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing generation receipt')
        except (ValueError, OSError) as exc:
            errors.append(f"{job['id']}: {exc}")
    cal_png = render_dir / 'calendar-card.png'
    if not cal_png.is_file():
        errors.append('Missing calendar-card.png')
    else:
        try:
            if dimensions(cal_png) != (1080, 1440):
                errors.append('Calendar card must be 1080x1440')
        except ValueError as exc:
            errors.append('Calendar card: ' + str(exc))
    copy_text = json.dumps(campaign['copy'], ensure_ascii=False)
    for term in ('全网最低', '全网第一', '必买', '销量第一', '100% 有效', '绝对最低'):
        if term in copy_text:
            errors.append('Unsupported marketing claim: ' + term)
    if a.copy:
        text = a.copy.read_text()
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    warnings.append('Solar-term dates are reference values; lunar festival and platform calendars require confirmation.')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'warnings': warnings,
              'renders': len(renders), 'calendar_items': len(calendar), 'solar_terms': len(terms),
              'sizes': [s['id'] for s in sizes],
              'limits': 'Pixels, copy length, dates and phase order are checked. Brand fit, cultural sensitivity and actual platform mechanics need human review.'}
    save(render_dir / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
