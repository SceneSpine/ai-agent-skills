#!/usr/bin/env python3
"""Render responsive H5 invitation, editable 1080x1620 SVG and optional PNG."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path
from audit_invitation import dimensions
from plan_invitation import digest

def uri(path: Path) -> str:
    b = path.read_bytes()
    mime = 'image/png' if b.startswith(b'\x89PNG') else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(b).decode()

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--png', action='store_true')
    p.add_argument('--chrome')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    event = plan['event']
    for job in plan['jobs']:
        path = a.plan.parent / job['output']
        dimensions(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed image: ' + job['id'])
    a.out.mkdir(parents=True, exist_ok=True)
    stationery = next(j for j in plan['jobs'] if j['id'] == 'stationery')
    venue = next(j for j in plan['jobs'] if j['id'] == 'venue')
    agenda = ''.join(f'<li><time>{html.escape(x["time"])}</time><span>{html.escape(x["label"])}</span></li>' for x in event['agenda'])
    rsvp_line = ('<a class="rsvp" href="' + html.escape(event['rsvp_url']) + '" target="_blank" rel="noopener">前往 RSVP 表单</a>'
                 if event.get('rsvp_url') else '<button class="rsvp" id="reply">回复此邀请</button>')
    contact = html.escape(event.get('contact') or '请联系主办人确认出席')
    template = (Path(__file__).resolve().parents[1] / 'templates/invitation.html').read_text()
    page = (template
        .replace('{{TITLE}}', html.escape(event['title']))
        .replace('{{TYPE}}', html.escape(event['type_label']))
        .replace('{{NAMES}}', html.escape(event['names']))
        .replace('{{DATE}}', event['date'].replace('-', ' . '))
        .replace('{{DATE_ISO}}', event['date'])
        .replace('{{WEEKDAY}}', html.escape(event['weekday']))
        .replace('{{TIME}}', event['start'] + ' — ' + event['end'])
        .replace('{{START_TIME}}', event['start'])
        .replace('{{CITY}}', html.escape(event['city']))
        .replace('{{VENUE}}', html.escape(event['venue']))
        .replace('{{ADDRESS}}', html.escape(event['address']))
        .replace('{{GUESTS}}', str(event['guests']))
        .replace('{{STYLE_LABEL}}', html.escape(event['style_label']))
        .replace('{{INVITE_LINE}}', html.escape(event['invitation_line']))
        .replace('{{STATIONERY}}', uri(a.plan.parent / stationery['output']))
        .replace('{{VENUE_IMG}}', uri(a.plan.parent / venue['output']))
        .replace('{{AGENDA}}', agenda)
        .replace('{{RSVP_BY}}', event['rsvp_by'])
        .replace('{{RSVP_LINE}}', rsvp_line)
        .replace('{{CONTACT}}', contact)
        .replace('{{PALETTE0}}', event['palette'][0])
        .replace('{{PALETTE1}}', event['palette'][1])
        .replace('{{PALETTE2}}', event['palette'][2])
        .replace('{{PALETTE3}}', event['palette'][3] if len(event['palette']) > 3 else event['palette'][0])
        .replace('{{FONT_DISPLAY}}', event['font_display'])
        .replace('{{FONT_BODY}}', event['font_body'])
        .replace('{{ICS}}', html.escape(event['slug']) + '.ics')
        .replace('{{ADDRESS_JSON}}', json.dumps(event['address'], ensure_ascii=False).replace('</', '<\\/')))
    (a.out / 'invitation.html').write_text(page, encoding='utf-8')
    shutil.copyfile(a.plan.parent / 'invitation.ics', a.out / (event['slug'] + '.ics'))
    p0, p1, p2, p3 = (event['palette'] + [event['palette'][0]])[:4]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1620" viewBox="0 0 1080 1620">
<rect width="1080" height="1620" fill="{p1}"/>
<g id="photo"><image x="0" y="0" width="1080" height="760" preserveAspectRatio="xMidYMid slice" href="{uri(a.plan.parent / stationery['output'])}"/><rect x="0" y="620" width="1080" height="140" fill="url(#fade)"/></g>
<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p1}" stop-opacity="0"/><stop offset="1" stop-color="{p1}" stop-opacity="1"/></linearGradient></defs>
<g id="typography" font-family="{html.escape(event['font_body']).replace('"', '&quot;')}" fill="{p0}">
<text x="76" y="818" font-size="16" letter-spacing="6">{html.escape(event['type_label']).upper()} / {html.escape(event['style_label'])}</text>
<text x="76" y="902" font-family="{html.escape(event['font_display']).replace('"', '&quot;')}" font-size="76">{html.escape(event['title'])}</text>
<text x="76" y="960" font-size="21">{html.escape(event['invitation_line'])}</text>
<line x1="76" y1="1002" x2="1004" y2="1002" stroke="{p3}" stroke-width="1"/>
<text x="76" y="1072" font-size="18" letter-spacing="4">DATE</text><text x="76" y="1120" font-size="36">{event['date']} · {html.escape(event['weekday'])}</text>
<text x="560" y="1072" font-size="18" letter-spacing="4">TIME</text><text x="560" y="1120" font-size="36">{event['start']} — {event['end']}</text>
<text x="76" y="1192" font-size="18" letter-spacing="4">PLACE</text><text x="76" y="1240" font-size="30">{html.escape(event['venue'])}</text><text x="76" y="1280" font-size="19">{html.escape(event['address'])}</text>
</g>
<g id="venue-image"><image x="76" y="1330" width="928" height="180" preserveAspectRatio="xMidYMid slice" href="{uri(a.plan.parent / venue['output'])}"/><rect x="76" y="1330" width="928" height="180" fill="none" stroke="{p0}" stroke-width="1"/></g>
<g id="footer" font-family="{html.escape(event['font_body']).replace('"', '&quot;')}" fill="{p0}">
<text x="76" y="1552" font-size="17">RSVP by {event['rsvp_by']} · {html.escape(event['contact'] or '请联系主办人')}</text>
<text x="76" y="1582" font-size="14">{html.escape(event['city'])} · invitation {(event['slug'] or 'event')[:28]}</text>
</g></svg>'''
    (a.out / 'invitation-poster.svg').write_text(svg, encoding='utf-8')
    (a.out / 'poster.html').write_text(
        '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#fff}img{display:block;width:1080px;height:1620px}</style></head>'
        '<body><img src="invitation-poster.svg" alt="invitation poster"></body></html>', encoding='utf-8')
    if a.png:
        chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit('HTML + SVG + ICS ready. PNG needs Chrome/Chromium.')
        target = (a.out / 'invitation-poster.png').resolve()
        with tempfile.TemporaryDirectory(prefix='invite-chrome-') as temp:
            command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                       '--allow-file-access-from-files', f'--user-data-dir={temp}', '--window-size=1080,1620',
                       '--force-device-scale-factor=1', '--virtual-time-budget=5000',
                       f'--screenshot={target}', (a.out / 'poster.html').resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=55)
            if result.returncode or not target.is_file():
                raise SystemExit('Chrome PNG failed; HTML + SVG retained.')
        if dimensions(target) != (1080, 1620):
            raise SystemExit('Unexpected poster dimensions')
    print(json.dumps({'out': str(a.out.resolve()), 'files': [f.name for f in a.out.iterdir() if f.is_file()]}, ensure_ascii=False))

if __name__ == '__main__':
    main()
