#!/usr/bin/env python3
"""Audit turnaround structure, pane count intent, raster integrity and visual review."""
from __future__ import annotations
import argparse, json, re, struct, zlib
from pathlib import Path
from plan_character import digest, save

CHECKS = ['silhouette', 'design', 'anatomy', 'sheet']

def png_info(path: Path) -> tuple[int, int, list[tuple[int, int, int]]]:
    b = path.read_bytes()
    if not b.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Character audit requires real PNG output.')
    offset, width, height, depth, color_type, compressed = 8, None, None, None, None, []
    while offset + 12 <= len(b):
        n = struct.unpack('>I', b[offset:offset + 4])[0]
        typ = b[offset + 4:offset + 8]
        payload = b[offset + 8:offset + 8 + n]
        if offset + 12 + n > len(b):
            raise ValueError('Truncated PNG')
        crc = struct.unpack('>I', b[offset + 8 + n:offset + 12 + n])[0]
        if zlib.crc32(typ + payload) & 0xffffffff != crc:
            raise ValueError('PNG CRC mismatch')
        if typ == b'IHDR':
            width, height, depth, color_type = *struct.unpack('>II', payload[:8]), payload[8], payload[9]
        if typ == b'IDAT':
            compressed.append(payload)
        if typ == b'IEND':
            break
        offset += 12 + n
    if not width or not height or not compressed:
        raise ValueError('Incomplete PNG')
    if depth != 8 or color_type not in (2, 6):
        return width, height, []
    channels = 3 if color_type == 2 else 4
    stride = width * channels
    raw = zlib.decompress(b''.join(compressed))
    if len(raw) < (stride + 1) * height:
        raise ValueError('PNG raster is truncated')
    previous = bytearray(stride)
    cursor, rows = 0, []
    for _ in range(min(16, height)):
        filt = raw[cursor]
        cursor += 1
        row = bytearray(raw[cursor:cursor + stride])
        cursor += stride
        for i in range(stride):
            left = row[i - channels] if i >= channels else 0
            up = previous[i]
            ul = previous[i - channels] if i >= channels else 0
            if filt == 1:
                row[i] = (row[i] + left) & 255
            elif filt == 2:
                row[i] = (row[i] + up) & 255
            elif filt == 3:
                row[i] = (row[i] + (left + up) // 2) & 255
            elif filt == 4:
                p = left + up - ul
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - ul)
                row[i] = (row[i] + (left if pa <= pb and pa <= pc else up if pb <= pc else ul)) & 255
        rows.append(row)
        previous = row
    samples = []
    for row in rows[:10]:
        for x in (3, width // 2, width - 4):
            i = x * channels
            samples.append(tuple(row[i:i + 3]))
    return width, height, samples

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
    if a.review_job:
        matches = [j for j in plan['jobs'] if j['id'] == a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or []) != set(CHECKS):
            p.error('Review needs a job, verdict, notes and all four checks.')
        job = matches[0]
        image = a.plan.parent / job['output']
        png_info(image)
        job['visual_review'] = {'verdict': a.verdict, 'checks': a.checks, 'notes': a.notes,
                                'image_sha256': digest(image), 'review_type': 'agent-or-human-visual-comparison'}
        save(a.plan, plan)
    errors, pending, images, backgrounds = [], [], [], {}
    if len(plan.get('design_lock', '')) < 12:
        errors.append('Design lock is too thin to support consistency.')
    turn = next((j for j in plan['jobs'] if j.get('kind') == 'turnaround'), None)
    expr = next((j for j in plan['jobs'] if j.get('kind') == 'expression'), None)
    if not turn or 'three equal vertical panels' not in turn['prompt'].lower():
        errors.append('Turnaround prompt does not request one aligned three-panel sheet.')
    if not expr or 'six head-and-shoulders portraits' not in expr['prompt']:
        errors.append('Expression prompt does not request exactly six portraits.')
    seen = set()
    for job in plan['jobs']:
        row = {'job': job['id'], 'state': job['state']}
        try:
            if job['state'] != 'succeeded':
                raise ValueError('Output not completed')
            image = a.plan.parent / job['output']
            w, h, samples = png_info(image)
            row['size'] = [w, h]
            if min(w, h) < 700:
                raise ValueError('Short edge below 700 px')
            if abs(w / h - 4 / 3) > 0.04:
                raise ValueError('Sheet must be 4:3 for the aligned panel layout')
            sha = digest(image)
            if sha in seen:
                raise ValueError('Duplicate raster reused')
            seen.add(sha)
            if job.get('sha256') != sha:
                raise ValueError('Raster changed after generation/import')
            if not (job.get('task_id') or job.get('external_receipt')):
                raise ValueError('Missing real generation receipt')
            if samples:
                mean = tuple(sum(x[i] for x in samples) // len(samples) for i in range(3))
                backgrounds[job['id']] = list(mean)
                if min(mean) < 130 or max(mean) - min(mean) > 60:
                    row['ground_warning'] = f'Top sample {mean} is not a clean neutral ground'
            review = job.get('visual_review') or {}
            if review.get('verdict') == 'fail':
                raise ValueError('Visual review failed this image')
            if not (review.get('verdict') == 'pass' and review.get('image_sha256') == sha
                    and set(review.get('checks', [])) == set(CHECKS)):
                pending.append(job['id'])
        except (ValueError, OSError, struct.error, zlib.error) as exc:
            errors.append(f"{job['id']}: {exc}")
        images.append(row)
    if a.copy:
        text = a.copy.read_text()
        for term in ('100%复刻', '绝对一致', '可直接开模', '永久免费', '全网第一'):
            if term in text:
                errors.append('Unsupported claim: ' + term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}', text):
            errors.append('Potential credential in copy')
    report = {'technical_pass': not errors, 'ready_to_publish': not errors and not pending,
              'visual_review_pending': pending, 'errors': errors, 'images': images,
              'sheet_ground_samples': backgrounds,
              'panel_expectation': {'turnaround': '3 equal vertical panels', 'expressions': '3x2 grid'},
              'limits': 'Automated checks verify structure, files, dimensions and provenance. Pane count, silhouette and identity require visual inspection.'}
    save(a.plan.parent / 'audit-report.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or (pending and not a.allow_unreviewed):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
