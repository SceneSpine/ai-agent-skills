#!/usr/bin/env python3
"""Audit event dates, RSVP logic, typography, palette contrast, rasters and visual review."""
from __future__ import annotations
import argparse, datetime as dt, json, re, struct, zlib
from pathlib import Path
from plan_invitation import digest, save

CHECKS = ['atmosphere', 'composition', 'palette', 'artifact']

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n') or len(b) < 33:
        raise ValueError('Invitation audit requires PNG output.')
    return struct.unpack('>II', b[16:24])

def luminance(hex_color: str) -> float:
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    vals = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]

def contrast(a: str, b: str) -> float:
    l1, l2 = sorted((luminance(a), luminance(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--copy', type=Path, help='Optional event.json or copy file')
    p.add_argument('--review-job')
    p.add_argument('--verdict', choices=['pass', 'fail'])
    p.add_argument('--notes')
    p.add_argument('--checks', nargs='+', choices=CHECKS)
    p.add_argument('--allow-unreviewed', action='store_true')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    event = plan['event']
    if a.review_job:
        matches = [j for j in plan['jobs'] if j['id'] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs a job, verdict, notes and all four checks.')
        job = matches[0]
        image = a.plan.parent / job['output']
        dimensions(image)
        job['visual_review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                                'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        save(a.plan, plan)
    errors, warnings, pending, images = [], [], [], []
    try:
        start = dt.datetime.fromisoformat(event['start_iso'])
        end = dt.datetime.fromisoformat(event['end_iso'])
        rsvp = dt.date.fromisoformat(event['rsvp_by'])
        if end <= start:
            errors.append('Event end must be after start.')
        if rsvp >= start.date():
            errors.append('RSVP deadline must be before the event date.')
        if event['date'] != start.date().isoformat():
            errors.append('Event date and start timestamp disagree.')
    except (KeyError, ValueError) as exc:
        errors.append('Invalid event datetime: ' + str(exc))
    if not event.get('names', '').strip():
        errors.append('Host/couple names are empty.')
    if len(event.get('venue', '').strip()) < 2:
        errors.append('Venue is too short.')
    if '待确认' in event.get('address', ''):
        warnings.append('Detailed address still contains 待确认; replace before publishing.')
    if not event.get('rsvp_url'):
        warnings.append('No external RSVP URL; H5 uses on-page reply/contact guidance.')
    if not event.get('contact'):
        warnings.append('No contact string; host must add a real contact before distribution.')
    style = plan.get('style_rules', {})
    for key in ('display', 'body', 'direction', 'ornament'):
        if not style.get(key):
            errors.append('Missing style rule: ' + key)
    palette = event.get('palette', [])
    if len(palette) < 3:
        errors.append('Palette needs at least three colors.')
    else:
        ratio = contrast(palette[0], palette[2])
        if ratio < 4.5:
            errors.append(f'Primary text/background contrast {ratio:.2f} is below 4.5:1.')
    ics = a.plan.parent / 'invitation.ics'
    if not ics.is_file():
        errors.append('Missing invitation.ics')
    else:
        body = ics.read_text()
        if 'BEGIN:VEVENT' not in body or 'DTSTART;TZID=Asia/Shanghai:' not in body:
            errors.append('ICS lacks a valid event or Shanghai timezone anchor.')
        if 'SUMMARY:' not in body or 'LOCATION:' not in body:
            errors.append('ICS lacks summary or location.')
    seen = set()
    for job in plan['jobs']:
        row = {'job': job['id'], 'state': job['state']}
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Output not completed')
            image = a.plan.parent / job['output']
            w, h = dimensions(image)
            row['size'] = [w, h]
            expected = 3 / 4 if job['id'] == 'stationery' else 4 / 3
            if abs(w / h - expected) > 0.05:
                raise ValueError(f"Wrong aspect for {job['id']}: {w}x{h}")
            if min(w, h) < 700:
                raise ValueError('Short edge below 700 px')
            sha = digest(image)
            if sha in seen:
                raise ValueError('Duplicate raster')
            seen.add(sha)
            if job.get('sha256') != sha:
                raise ValueError('Raster changed after generation/import')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing generation receipt')
            review = job.get('visual_review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == sha
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(job['id'])
        except (ValueError, OSError, struct.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    if a.copy:
        text = a.copy.read_text()
        for term in ('全网最美', '绝对高端', '保证满意', '最奢华', '顶级天花板'):
            if term in text:
                errors.append('Unsupported claim: ' + term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'warnings': warnings,
              'images': images, 'contrast': round(contrast(palette[0], palette[2]), 2) if len(palette) >= 3 else None,
              'limits': 'Automated checks verify data logic, files, raster shape and provenance. Wording, hierarchy and real-world venue accuracy need human review.'}
    save(a.plan.parent / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
