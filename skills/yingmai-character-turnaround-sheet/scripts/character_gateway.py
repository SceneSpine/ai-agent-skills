#!/usr/bin/env python3
"""SceneSpine gateway with a hard <4-credit and <=3-paid-image batch guard."""
from __future__ import annotations
import argparse, hashlib, json, mimetypes, os, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
from plan_character import digest, save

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
    headers = {'Authorization': 'Bearer ' + key(), 'Accept': 'application/json',
               'User-Agent': 'yingmai-character/1.0'}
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
        raise ValueError('Provider rejected the request; inspect the provider dashboard.')
    return result

def upload(path: Path) -> str:
    boundary = '----Character' + uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or 'image/png'
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="reference{path.suffix}"\r\n'
            f'Content-Type: {mime}\r\n\r\n').encode() + path.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request(BASE + '/files', data=body, method='POST',
        headers={'Authorization': 'Bearer ' + key(),
                 'Content-Type': 'multipart/form-data; boundary=' + boundary})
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
    raise ValueError('Output is not a decodable PNG/JPEG raster')

def validate_refs(plan: dict) -> None:
    for ref in plan.get('reference_images', []):
        if digest(Path(ref['path'])) != ref['sha256']:
            raise ValueError('Reference changed after planning; create a new plan.')

def price(model: str, resolution: str, quality: str) -> float:
    items = request('GET', '/models?kind=image')['data']['items']
    row = next((x for x in items if x['id'] == model), None)
    if not row:
        raise ValueError('Unknown model ID; refresh with the models command.')
    for tier in row.get('price_tiers', []):
        if tier['resolution'] == resolution and tier['quality'] == quality:
            return float(tier['credits'])
    raise ValueError('Model does not publish this resolution/quality tier.')

def log_event(run: Path, payload: dict) -> None:
    with (run / 'generation-log.jsonl').open('a', encoding='utf-8') as fh:
        fh.write(json.dumps(payload, ensure_ascii=False) + '\n')

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['models', 'balance', 'estimate', 'generate', 'import'])
    p.add_argument('--plan', type=Path)
    p.add_argument('--model', default=MODEL)
    p.add_argument('--resolution', choices=['1K', '2K', '4K'], default='1K')
    p.add_argument('--quality', choices=['low', 'medium', 'high'], default='low')
    p.add_argument('--job')
    p.add_argument('--wait', type=int, default=45)
    p.add_argument('--image', type=Path)
    p.add_argument('--receipt')
    p.add_argument('--max-paid', type=int, default=3, help='Batch cap including already-generated icon/evidence')
    p.add_argument('--already-paid', type=int, default=0, help='Paid images already used for this skill')
    a = p.parse_args()
    if a.command in ('models', 'balance'):
        path = '/models?kind=image' if a.command == 'models' else '/account/balance'
        data = request('GET', path)['data']
        if a.command == 'balance':
            data = {k: data.get(k) for k in ('available_credits', 'open_api_held_credits')}
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if not a.plan:
        p.error('--plan required')
    plan = json.loads(a.plan.read_text())
    validate_refs(plan)
    jobs = [j for j in plan['jobs'] if not a.job or j['id'] == a.job]
    if not jobs:
        p.error('Unknown job ID')
    submitted = sum(1 for j in plan['jobs'] if j.get('task_id') or j.get('external_receipt'))
    if a.already_paid + submitted + (1 if a.command == 'generate' and not jobs[0].get('task_id') else 0) > a.max_paid:
        raise ValueError(f'Batch image cap reached: {a.already_paid} existing + {submitted} plan images + this job > {a.max_paid}.')
    if a.command == 'estimate':
        unit = price(a.model, a.resolution, a.quality)
        if unit >= 4:
            raise ValueError(f'{unit} credits/image violates the strict <4 credit budget.')
        log = {'command': 'estimate', 'model': a.model, 'resolution': a.resolution, 'quality': a.quality,
               'unit_credits': unit, 'jobs': len(jobs), 'already_paid': a.already_paid,
               'estimated_new_credits': unit * len(jobs), 'batch_cap': a.max_paid}
        log_event(a.plan.parent, log)
        print(json.dumps(log, ensure_ascii=False, indent=2))
        return
    if a.command == 'import':
        if len(jobs) != 1 or not a.image or not a.receipt:
            p.error('Import requires --job, --image and --receipt')
        job = jobs[0]
        if job['state'] not in ('planned', 'external'):
            raise ValueError('Refusing to overwrite an existing provider task.')
        w, h = dimensions(a.image)
        target = a.plan.parent / job['output']
        if a.image.resolve() != target.resolve():
            target.write_bytes(a.image.read_bytes())
        job.update(state='succeeded', provider='external', external_receipt=a.receipt,
                   sha256=digest(target), width=w, height=h, visual_review=None)
        save(a.plan, plan)
        print('Imported a real raster; visual review is still required.')
        return
    if a.model != MODEL:
        raise ValueError(f'This production run is pinned to {MODEL}; do not switch to a >=4-credit tier.')
    unit = price(MODEL, a.resolution, a.quality)
    if unit >= 4:
        raise ValueError(f'{unit} credits/image violates the hard <4 credit budget.')
    for job in jobs:
        if job['state'] == 'succeeded':
            if not (a.plan.parent / job['output']).is_file():
                raise ValueError('Succeeded file is missing; restore it instead of paying again.')
            continue
        if job['state'] in ('failed', 'cancelled'):
            raise ValueError(f"{job['id']} is terminal; create a new run for an intentional retry.")
        spec = {'model_id': MODEL, 'resolution': a.resolution, 'quality': a.quality, 'ratio': job['ratio']}
        fingerprint = hashlib.sha256(json.dumps({'prompt': job['prompt'], 'spec': spec}, sort_keys=True).encode()).hexdigest()
        if job.get('task_id') and job.get('fingerprint') != fingerprint:
            raise ValueError('Job changed after submission; create a new plan.')
        file_ids = []
        if not job.get('task_id'):
            for ref in plan.get('reference_images', []):
                if not ref.get('file_id'):
                    ref['file_id'] = upload(Path(ref['path']))
                    save(a.plan, plan)
                file_ids.append(ref['file_id'])
            job.setdefault('idempotency_key', 'character-' + uuid.uuid4().hex)
            job.update(fingerprint=fingerprint, spec=spec, state='submitting')
            save(a.plan, plan)
            body = dict(spec, prompt=job['prompt'], n=1)
            if file_ids:
                body['reference_file_ids'] = file_ids
            result = request('POST', '/images/generations', body, job['idempotency_key'])
            job.update(task_id=result['data']['task_id'], provider='scenespine', state='pending')
            save(a.plan, plan)
        deadline = time.monotonic() + max(0, min(a.wait, 55))
        while True:
            data = request('GET', '/tasks/' + urllib.parse.quote(job['task_id']))['data']
            if data.get('status') == 'succeeded':
                result = data.get('result') or {}
                urls = result.get('refs') or ([result['ref']] if result.get('ref') else [])
                if not urls or urllib.parse.urlparse(urls[0]).scheme != 'https':
                    raise ValueError('Task returned no secure output URL.')
                target = a.plan.parent / job['output']
                part = target.with_suffix('.part')
                with urllib.request.urlopen(urls[0], timeout=90) as response:
                    part.write_bytes(response.read())
                w, h = dimensions(part)
                if min(w, h) < 700:
                    raise ValueError('Generated raster is below the 700 px short-edge floor.')
                part.replace(target)
                job.update(state='succeeded', sha256=digest(target), width=w, height=h,
                           settled_credits=result.get('credits') or data.get('settled_credits'))
                save(a.plan, plan)
                log = {'command': 'generate', 'job': job['id'], 'model': MODEL, 'resolution': a.resolution,
                       'quality': a.quality, 'credits': job.get('settled_credits'), 'task_id': job['task_id'],
                       'sha256': job['sha256'], 'output': job['output'], 'width': w, 'height': h}
                log_event(a.plan.parent, log)
                break
            if data.get('status') in ('failed', 'cancelled'):
                job['state'] = data['status']
                save(a.plan, plan)
                raise ValueError(f"Task {job['task_id']} {data['status']}; no automatic paid retry.")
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
