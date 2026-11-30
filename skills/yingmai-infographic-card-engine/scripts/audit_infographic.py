#!/usr/bin/env python3
"""Audit source traceability, numeric claims, long-image dimensions and visual review."""
from __future__ import annotations
import argparse, json, re, struct
from pathlib import Path
from plan_infographic import digest, save

CHECKS = ['metaphor', 'composition', 'palette', 'artifact']
NUM = re.compile(r'\d+(?:\.\d+)?\s*(?:%|mg|小时|分钟|倍|岁|天|h)|(?:\d+/\d+)')

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n') or len(b) < 33:
        raise ValueError('Infographic audit requires PNG.')
    return struct.unpack('>II', b[16:24])

def norm(token: str) -> str:
    return re.sub(r'\s+', '', token).lower()

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--html', type=Path)
    p.add_argument('--png', type=Path)
    p.add_argument('--review-asset')
    p.add_argument('--verdict', choices=['pass', 'fail'])
    p.add_argument('--notes')
    p.add_argument('--checks', nargs='+', choices=CHECKS)
    p.add_argument('--copy', type=Path)
    p.add_argument('--allow-unreviewed', action='store_true')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    run = a.plan.parent
    layout = plan['layout']
    ledger = plan['ledger']
    if a.review_asset:
        matches = [j for j in plan['backgrounds'] if j['id'] == a.review_asset]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs an asset, verdict, notes and all four checks.')
        job = matches[0]
        image = run / job['output']
        dimensions(image)
        job['visual_review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                                'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        save(a.plan, plan)
    errors, warnings, pending = [], [], []
    facts = ledger.get('facts', [])
    if not 3 <= len(facts) <= 8:
        errors.append('Fact ledger must contain 3–8 entries.')
    ids = {f['id'] for f in facts}
    whitelist = norm(' '.join(f['claim'] + ' ' + f.get('value', '') for f in facts))
    for fact in facts:
        if not fact.get('source') or len(fact['source'].strip()) < 2:
            errors.append(f"{fact['id']}: missing source")
        if not fact.get('claim'):
            errors.append(f"{fact['id']}: missing claim")
    section_tokens = []
    for section in layout['sections']:
        for fid in section.get('fact_ids', []):
            if fid not in ids:
                errors.append(f"{section['id']}: unknown fact id {fid}")
        text = ' '.join([section.get('title', ''), section.get('body', ''), section.get('stat', '')]
                        + [x.get('claim', '') + ' ' + x.get('value', '') for x in section.get('items', [])])
        if len(section.get('body', '')) > 90:
            errors.append(f"{section['id']}: body exceeds 90 characters")
        for token in NUM.findall(text):
            section_tokens.append(token)
            if norm(token) not in whitelist:
                errors.append(f"{section['id']}: number '{token}' does not trace to the fact ledger")
    if len({f['source'] for f in facts}) < 2:
        warnings.append('Only one distinct source; consider adding an independent source.')
    if layout.get('width_px') != 1200:
        errors.append('Layout width must be 1200 px.')
    if layout.get('height_px', 0) < 2400:
        errors.append('Layout height must be at least 2400 px.')
    source_section = next((s for s in layout['sections'] if s['id'] == 'sources'), None)
    if not source_section or set(source_section.get('fact_ids', [])) != ids:
        errors.append('Source section must cite every fact in the ledger.')
    if a.html:
        if not a.html.is_file():
            errors.append('HTML output missing')
        else:
            text = a.html.read_text()
            if '{{' in text:
                errors.append('HTML still contains template placeholders')
            if '来源与方法' not in text or '每个数字都能回到原文' not in text:
                errors.append('HTML lacks the source/method section')
    else:
        errors.append('--html is required for publication audit')
    if a.png:
        try:
            w, h = dimensions(a.png)
            if w != 1200:
                errors.append(f'PNG width is {w}, need 1200')
            if h < 2400:
                errors.append(f'PNG height {h} is below 2400')
            if abs(h - layout['height_px']) > 2:
                errors.append(f'PNG height {h} differs from layout {layout["height_px"]}')
        except (ValueError, OSError) as exc:
            errors.append('PNG: ' + str(exc))
    else:
        errors.append('--png is required for publication audit')
    for job in plan['backgrounds']:
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Illustration not completed')
            image = run / job['output']
            w, h = dimensions(image)
            if min(w, h) < 700 or abs(w / h - 0.75) > 0.05:
                raise ValueError(f'Illustration must be 3:4 and >=700 px, got {w}x{h}')
            if job.get('sha256') != digest(image):
                raise ValueError('Illustration changed after generation')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing generation receipt')
            review = job.get('visual_review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == digest(image)
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(job['id'])
        except (ValueError, OSError) as exc:
            errors.append(f"{job['id']}: {exc}")
    if a.copy:
        text = a.copy.read_text()
        for term in ('研究表明', '包治', '绝对有效', '100% 准确', '投资建议'):
            if term in text:
                errors.append('Unsourced or out-of-scope claim: ' + term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'warnings': warnings,
              'facts': len(facts), 'unique_sources': len({f['source'] for f in facts}),
              'numbered_claims': sorted(set(section_tokens)), 'long_image': [1200, layout['height_px']],
              'limits': 'The audit verifies traceability to the supplied ledger, not external truth. A human must confirm source quality, population and date.'}
    save(run / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
