#!/usr/bin/env python3
"""Audit shot timing, narrative coverage, route order, stills and visual review."""
from __future__ import annotations
import argparse, json, re, struct
from pathlib import Path
from plan_vlog import digest, save

CHECKS = ['composition', 'color', 'light', 'story']
TRANSITIONS = {'cut', 'match-cut', 'whip-pan', 'speed-ramp', 'fade', 'sound-bridge', 'hard-cut'}

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n') or len(b) < 33:
        raise ValueError('Vlog audit requires PNG.')
    return struct.unpack('>II', b[16:24])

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
    if a.review_job:
        matches = [j for j in plan['backgrounds'] if j['id'] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs a job, verdict, notes and all four checks.')
        job = matches[0]
        image = run / job['output']
        dimensions(image)
        job['visual_review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                                'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        save(a.plan, plan)
    errors, warnings, pending, images = [], [], [], []
    shots = plan.get('shots', [])
    if len(shots) != 12:
        errors.append(f'Need 12 shots, found {len(shots)}')
    total = sum(s['duration_s'] for s in shots)
    if not shots or abs(total - plan['target_duration_s']) > plan['target_duration_s'] * 0.10:
        errors.append(f'Total duration {total}s differs more than 10% from target {plan["target_duration_s"]}s')
    ids, seen_starts = set(), set()
    roles = set()
    loc_order = []
    for index, shot in enumerate(shots):
        if shot['id'] in ids:
            errors.append('Duplicate shot ID ' + shot['id'])
        ids.add(shot['id'])
        if shot['start_s'] in seen_starts:
            errors.append('Duplicate start time at ' + shot['id'])
        seen_starts.add(shot['start_s'])
        if shot['transition_out'] not in TRANSITIONS:
            errors.append(f"{shot['id']}: invalid transition {shot['transition_out']}")
        if shot['duration_s'] < 2:
            errors.append(f"{shot['id']}: duration below 2 seconds")
        roles.add(shot['role'])
        if shot['location'] in plan['locations']:
            loc_order.append(plan['locations'].index(shot['location']))
        else:
            errors.append(f"{shot['id']}: unknown location {shot['location']}")
        if not plan.get('drone') and '航拍' in shot['framing']:
            errors.append(f"{shot['id']}: drone framing while drone is disabled")
    if any(loc_order[i] > loc_order[i + 1] for i in range(len(loc_order) - 1)):
        errors.append('Route order backtracks between shots')
    if not {'establish', 'detail', 'action', 'closing'}.issubset(roles):
        errors.append('Storyboard lacks establish/detail/action/closing coverage')
    for act, expected in (('act1', 4), ('act2', 4), ('act3', 4)):
        count = sum(1 for s in shots if s['act'] == act)
        if count != expected:
            errors.append(f'{act} has {count} shots, expected {expected}')
    bg_ids = {j['id'] for j in plan['backgrounds']}
    for shot in shots:
        if shot.get('mood_frame') and shot['mood_frame'] not in bg_ids:
            errors.append(f"{shot['id']}: unknown mood frame")
    submitted = 0
    seen = set()
    for job in plan['backgrounds']:
        row = {'job': job['id'], 'state': job['state']}
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Mood still not completed')
            image = run / job['output']
            w, h = dimensions(image)
            row['size'] = [w, h]
            if abs(w / h - 16 / 9) > 0.04 or min(w, h) < 560:
                raise ValueError('Mood still must be 16:9 and at least 560 px high')
            sha = digest(image)
            if sha in seen:
                raise ValueError('Duplicate mood still')
            seen.add(sha)
            if job.get('sha256') != sha:
                raise ValueError('Mood still changed after generation')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing generation receipt')
            submitted += 1
            review = job.get('visual_review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == sha
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(job['id'])
        except (ValueError, OSError) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    warnings.append('Only two real mood stills exist; the other ten frames are typographic storyboard cards, not fake footage.')
    if a.copy:
        text = a.copy.read_text()
        for term in ('保证出片', '必上热门', '全网最美', '100% 真实', '零风险'):
            if term in text:
                errors.append('Unsupported claim: ' + term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'warnings': warnings,
              'images': images, 'shots': len(shots), 'total_duration_s': total,
              'paid_stills': submitted,
              'limits': 'Timing, roles, route order and files are checked. Story quality, location accuracy and visual continuity require human review.'}
    save(run / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
