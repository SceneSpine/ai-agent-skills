#!/usr/bin/env python3
"""SceneSpine no-text background gateway with strict cost and batch caps."""
from __future__ import annotations
import argparse, hashlib, json, os, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
from plan_thumbnail import digest, save

BASE = (os.environ.get('SCENESPINE_API_BASE') or 'https://scenespine.cn/api/open/v1').rstrip('/')
MODEL = 'prod_50ad2d0cb757'

def key() -> str:
    value = os.environ.get('SCENESPINE_API_KEY', '').strip()
    f = Path.home() / '.config/scenespine/api_key'
    if not value and f.is_file():
        value = f.read_text().strip().splitlines()[0]
    if not value:
        raise ValueError('API_KEY_NOT_CONFIGURED: see references/setup-troubleshooting-guide.md')
    return value

def request(method: str, path: str, body: dict | None = None, idem: str | None = None) -> dict:
    headers = {'Authorization': 'Bearer ' + key(), 'Accept': 'application/json', 'User-Agent': 'yingmai-thumbnail/1.0'}
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode()
        headers['Content-Type'] = 'application/json'
    if idem:
        headers['Idempotency-Key'] = idem
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=90) as response:
        result = json.load(response)
    if result.get('ok') is False:
        raise ValueError('Provider rejected request.')
    return result

def upload(path: Path) -> str:
    import mimetypes
    boundary = '----Thumb' + uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or 'image/png'
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="reference{path.suffix}"\r\n'
            f'Content-Type: {mime}\r\n\r\n').encode() + path.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request(BASE + '/files', data=body, method='POST',
        headers={'Authorization': 'Bearer ' + key(), 'Content-Type': 'multipart/form-data; boundary=' + boundary})
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.load(response)['data']['file_id']

def dimensions(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if b.startswith(b'\x89PNG\r\n\x1a\n') and len(b) > 24:
        import struct
        return struct.unpack('>II', b[16:24])
    if b.startswith(b'\xff\xd8'):
        import struct
        i = 2
        while i + 9 < len(b):
            if b[i] != 255:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xc0, 0xc1, 0xc2):
                h, w = struct.unpack('>HH', b[i + 5:i + 9])
                return w, h
            i += 2 + int.from_bytes(b[i + 2:i + 4], 'big')
    raise ValueError('Not a decodable PNG/JPEG')

def price(model: str, resolution: str, quality: str) -> float:
    items = request('GET', '/models?kind=image')['data']['items']
    row = next((x for x in items if x['id'] == model), None)
    if not row:
        raise ValueError('Unknown model.')
    for tier in row.get('price_tiers', []):
        if tier['resolution'] == resolution and tier['quality'] == quality:
            return float(tier['credits'])
    raise ValueError('Unpublished tier.')

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['models', 'balance', 'estimate', 'generate', 'import'])
    p.add_argument('--plan', type=Path)
    p.add_argument('--model', default=MODEL)
    p.add_argument('--resolution', default='1K', choices=['1K', '2K', '4K'])
    p.add_argument('--quality', default='low', choices=['low', 'medium', 'high'])
    p.add_argument('--job')
    p.add_argument('--wait', type=int, default=45)
    p.add_argument('--image', type=Path)
    p.add_argument('--receipt')
    p.add_argument('--max-paid', type=int, default=3)
    p.add_argument('--already-paid', type=int, default=0)
    a = p.parse_args()
    if a.command in ('models', 'balance'):
        data = request('GET', '/models?kind=image')['data'] if a.command == 'models' else request('GET', '/account/balance')['data']
        if a.command == 'balance':
            data = {k: data.get(k) for k in ('available_credits', 'open_api_held_credits')}
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if not a.plan:
        p.error('--plan required')
    plan = json.loads(a.plan.read_text())
    for ref in plan.get('reference_images', []):
        if digest(Path(ref['path'])) != ref['sha256']:
            raise ValueError('Reference changed after planning.')
    jobs = [j for j in plan['backgrounds'] if not a.job or j['id'] == a.job]
    if not jobs:
        p.error('Unknown job ID')
    submitted = sum(1 for j in plan['backgrounds'] if j.get('task_id') or j.get('external_receipt'))
    if a.already_paid + submitted + (1 if a.command == 'generate' and not jobs[0].get('task_id') else 0) > a.max_paid:
        raise ValueError(f'Batch cap: {a.already_paid} existing + {submitted} plan + this job exceeds {a.max_paid}.')
    if a.command == 'estimate':
        unit = price(a.model, a.resolution, a.quality)
        if unit >= 4:
            raise ValueError(f'{unit} credits violates <4 budget.')
        log = {'command': 'estimate', 'model': a.model, 'resolution': a.resolution, 'quality': a.quality,
               'unit_credits': unit, 'jobs': len(jobs), 'already_paid': a.already_paid,
               'estimated_new_credits': unit * len(jobs), 'batch_cap': a.max_paid}
        with (a.plan.parent / 'generation-log.jsonl').open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(log, ensure_ascii=False) + '\n')
        print(json.dumps(log, ensure_ascii=False, indent=2))
        return
    if a.command == 'import':
        if len(jobs) != 1 or not a.image or not a.receipt:
            p.error('Import requires --job, --image and --receipt')
        job = jobs[0]
        if job['state'] not in ('planned', 'external'):
            raise ValueError('Refusing to overwrite a provider task.')
        w, h = dimensions(a.image)
        target = a.plan.parent / job['output']
        if a.image.resolve() != target.resolve():
            target.write_bytes(a.image.read_bytes())
        job.update(state='succeeded', provider='external', external_receipt=a.receipt, sha256=digest(target),
                   width=w, height=h, visual_review=None)
        save(a.plan, plan)
        print('Imported real image; visual review still required.')
        return
    if a.model != MODEL:
        raise ValueError(f'Pinned model is {MODEL}.')
    unit = price(MODEL, a.resolution, a.quality)
    if unit >= 4:
        raise ValueError(f'{unit} credits violates <4 budget.')
    for job in jobs:
        if job['state'] == 'succeeded':
            if not (a.plan.parent / job['output']).is_file():
                raise ValueError('Succeeded file missing; restore it.')
            continue
        if job['state'] in ('failed', 'cancelled'):
            raise ValueError(f"{job['id']} terminal; new run required.")
        spec = {'model_id': MODEL, 'resolution': a.resolution, 'quality': a.quality, 'ratio': '16:9'}
        fp = hashlib.sha256(json.dumps({'prompt': job['prompt'], 'spec': spec}, sort_keys=True).encode()).hexdigest()
        if job.get('task_id') and job.get('fingerprint') != fp:
            raise ValueError('Job changed after submission.')
        if not job.get('task_id'):
            ids = []
            for ref in plan.get('reference_images', []):
                if not ref.get('file_id'):
                    ref['file_id'] = upload(Path(ref['path']))
                    save(a.plan, plan)
                ids.append(ref['file_id'])
            job.setdefault('idempotency_key', 'thumb-' + uuid.uuid4().hex)
            job.update(fingerprint=fp, spec=spec, state='submitting')
            save(a.plan, plan)
            body = dict(spec, prompt=job['prompt'], n=1)
            if ids:
                body['reference_file_ids'] = ids
            result = request('POST', '/images/generations', body, job['idempotency_key'])
            job.update(task_id=result['data']['task_id'], provider='scenespine', state='pending')
            save(a.plan, plan)
        deadline = time.monotonic() + max(0, min(a.wait, 55))
        while True:
            data = request('GET', '/tasks/' + urllib.parse.quote(job['task_id']))['data']
            if data.get('status') == 'succeeded':
                result = data.get('result') or {}
                urls = result.get('refs') or ([result['ref']] if result.get('ref') else [])
                if not urls:
                    raise ValueError('No output URL.')
                target = a.plan.parent / job['output']
                part = target.with_suffix('.part')
                with urllib.request.urlopen(urls[0], timeout=90) as response:
                    part.write_bytes(response.read())
                w, h = dimensions(part)
                if abs(w / h - 16 / 9) > 0.04:
                    raise ValueError(f'Background is not 16:9: {w}x{h}')
                part.replace(target)
                job.update(state='succeeded', sha256=digest(target), width=w, height=h,
                           settled_credits=result.get('credits') or data.get('settled_credits'))
                save(a.plan, plan)
                with (a.plan.parent / 'generation-log.jsonl').open('a', encoding='utf-8') as fh:
                    fh.write(json.dumps({'command': 'generate', 'job': job['id'], 'model': MODEL,
                        'resolution': a.resolution, 'quality': a.quality, 'credits': job.get('settled_credits'),
                        'task_id': job['task_id'], 'sha256': job['sha256'], 'output': job['output'],
                        'width': w, 'height': h}, ensure_ascii=False) + '\n')
                break
            if data.get('status') in ('failed', 'cancelled'):
                job['state'] = data['status']
                save(a.plan, plan)
                raise ValueError(f"Task {job['task_id']} {data['status']}; no automatic retry.")
            if time.monotonic() >= deadline:
                break
            time.sleep(3)
        print(json.dumps({'job': job['id'], 'task_id': job.get('task_id'), 'state': job['state']}, ensure_ascii=False), flush=True)

if __name__ == '__main__':
    try:
        main()
    except urllib.error.HTTPError as exc:
        raise SystemExit(f'HTTP_{exc.code}: stopped; task history preserved.')
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(str(exc))
