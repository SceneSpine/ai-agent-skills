#!/usr/bin/env python3
"""Render a 12-frame cinematic Vlog storyboard, route map and optional PNG."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path
from audit_vlog import dimensions
from plan_vlog import digest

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
    backgrounds = {j['id']: j for j in plan['backgrounds']}
    for job in plan['backgrounds']:
        path = a.plan.parent / job['output']
        dimensions(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed mood still: ' + job['id'])
    a.out.mkdir(parents=True, exist_ok=True)
    positions = {'S01': 'center 42%', 'S02': '18% 58%', 'S09': 'center 48%', 'S11': '70% 55%', 'S12': 'center 45%'}
    camp_positions = {'S09': '28% bottom', 'S11': '64% bottom', 'S12': '46% bottom'}
    frames = []
    for shot in plan['shots']:
        if shot.get('mood_frame'):
            src = uri(a.plan.parent / backgrounds[shot['mood_frame']]['output'])
            pos = positions.get(shot['id'], 'center')
            if shot['mood_frame'] == 'camp-still':
                style = f'background-image:url({src});background-size:200% 200%;background-position:{camp_positions.get(shot["id"], "center bottom")}'
                live = 'MOOD BOARD / 2-UP'
            else:
                style = f'background-image:url({src});background-position:{pos}'
                live = 'MOOD STILL'
            visual = f'<div class="visual mood" style="{style}"><span class="sid">{shot["id"]}</span><span class="dur">{shot["duration_s"]}s</span><span class="live">{live}</span></div>'
        else:
            visual = f'<div class="visual card"><span class="sid">{shot["id"]}</span><span class="dur">{shot["duration_s"]}s</span><span class="glyph">{html.escape(shot["role"][:3].upper())}</span><span class="card-note">PRE-VIZ / 机位方案</span></div>'
        frames.append(f'''<figure class="frame {shot['act']}">{visual}<figcaption><div><strong>{html.escape(shot['title'])}</strong><span>{html.escape(shot['location'])}</span></div><p>{html.escape(shot['lens'])} · {html.escape(shot['movement'])}</p><small>{html.escape(shot['sound'])}</small></figcaption></figure>''')
    route_nodes = ''.join(f'<div class="node"><span>{i+1:02d}</span><strong>{html.escape(loc)}</strong></div>' for i, loc in enumerate(plan['locations']))
    acts = ' / '.join(f'{k.upper()} {v}' for k, v in plan['acts'].items())
    template = (Path(__file__).resolve().parents[1] / 'templates/storyboard.html').read_text()
    page = (template
        .replace('{{CITY}}', html.escape(plan['city']))
        .replace('{{TITLE}}', html.escape(plan['brief']))
        .replace('{{VIBE}}', html.escape(plan['vibe']))
        .replace('{{DURATION}}', f"{plan['target_duration_s']//60}:{plan['target_duration_s']%60:02d}")
        .replace('{{SHOT_COUNT}}', str(len(plan['shots'])))
        .replace('{{FRAMES}}', ''.join(frames))
        .replace('{{ROUTE}}', route_nodes)
        .replace('{{ACTS}}', html.escape(acts))
        .replace('{{SUNSET}}', html.escape(plan['sunset']))
        .replace('{{NOTES}}', html.escape('；'.join(plan['production_notes']))))
    (a.out / 'storyboard.html').write_text(page, encoding='utf-8')
    # Layered SVG summary: actual stills only where real mood frames exist.
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
           '<rect width="1800" height="1400" fill="#151917"/>',
           '<g id="header" font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#f2eee5">',
           f'<text x="70" y="78" font-size="15" letter-spacing="4">YINGMAI / VLOG STORYBOARD · {html.escape(plan["city"]).upper()}</text>',
           f'<text x="70" y="140" font-size="42">{html.escape(plan["brief"])}</text>',
           f'<text x="70" y="176" font-size="17" fill="#9da79b">{plan["target_duration_s"]}s · 12 SHOTS · {html.escape(plan["vibe"])}</text></g>']
    for i, shot in enumerate(plan['shots']):
        row, col = divmod(i, 4)
        x, y = 70 + col * 425, 220 + row * 300
        if shot.get('mood_frame'):
            src = uri(a.plan.parent / backgrounds[shot['mood_frame']]['output'])
            if shot['mood_frame'] == 'camp-still':
                svg.append(f'<g id="{shot["id"]}"><svg x="{x}" y="{y}" width="395" height="222" viewBox="0 360 1280 360" preserveAspectRatio="xMidYMid slice"><image x="0" y="0" width="1280" height="720" href="{src}"/></svg><rect x="{x}" y="{y}" width="395" height="222" fill="none" stroke="#364038"/></g>')
            else:
                svg.append(f'<g id="{shot["id"]}"><image x="{x}" y="{y}" width="395" height="222" preserveAspectRatio="xMidYMid slice" href="{src}"/><rect x="{x}" y="{y}" width="395" height="222" fill="none" stroke="#364038"/></g>')
        else:
            svg.append(f'<g id="{shot["id"]}"><rect x="{x}" y="{y}" width="395" height="222" fill="#202622" stroke="#39433b"/><text x="{x+22}" y="{y+48}" font-family="Georgia,serif" font-size="42" fill="#b9c4b7">{shot["id"]}</text><text x="{x+22}" y="{y+170}" font-family="sans-serif" font-size="14" fill="#7f8b80">PRE-VIZ / 机位方案</text></g>')
        svg.append(f'<g font-family="sans-serif" fill="#f2eee5"><text x="{x}" y="{y+252}" font-size="19">{html.escape(shot["title"])}</text><text x="{x}" y="{y+276}" font-size="13" fill="#9da79b">{html.escape(shot["lens"])} · {html.escape(shot["movement"])}</text></g>')
    svg.append(f'<g id="footer" font-family="sans-serif" fill="#9da79b"><text x="70" y="1250" font-size="14">ROUTE / {" → ".join(html.escape(x) for x in plan["locations"])}</text><text x="70" y="1280" font-size="14">2 张真实氛围剧照 + 3 帧营地气氛板裁切 + 7 帧预制分镜卡；路线为顺序示意。</text><text x="70" y="1340" font-size="13">AI mood stills · not documentary footage · 影脉科技 Harvey AI 工坊</text></g></svg>')
    (a.out / 'storyboard.svg').write_text('\n'.join(svg), encoding='utf-8')
    if a.png:
        chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit('HTML + SVG ready. PNG requires Chrome/Chromium.')
        target = (a.out / 'storyboard.png').resolve()
        with tempfile.TemporaryDirectory(prefix='vlog-chrome-') as temp:
            command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                       '--allow-file-access-from-files', f'--user-data-dir={temp}', '--window-size=1800,1400',
                       '--force-device-scale-factor=1', '--virtual-time-budget=5000',
                       f'--screenshot={target}', (a.out / 'storyboard.html').resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=55)
            if result.returncode or not target.is_file():
                raise SystemExit('Chrome PNG failed.')
        if dimensions(target) != (1800, 1400):
            raise SystemExit('Unexpected PNG dimensions')
    print(json.dumps({'out': str(a.out.resolve()), 'files': sorted(f.name for f in a.out.iterdir() if f.is_file())}, ensure_ascii=False))

if __name__ == '__main__':
    main()
