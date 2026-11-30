#!/usr/bin/env python3
"""Render a responsive character sheet, layered SVG and optional 1800x1400 PNG."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path
from audit_character import png_info
from plan_character import digest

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
    turn = next((j for j in plan['jobs'] if j.get('kind') == 'turnaround'), None)
    expr = next((j for j in plan['jobs'] if j.get('kind') == 'expression'), None)
    if not turn or not expr:
        p.error('Both turnaround and expression jobs are required.')
    for job in plan['jobs']:
        path = a.plan.parent / job['output']
        png_info(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed output: ' + job['id'])
    a.out.mkdir(parents=True, exist_ok=True)
    template = (Path(__file__).resolve().parents[1] / 'templates/character-sheet.html').read_text()
    page = (template.replace('{{TITLE}}', '角色三视图 / 六表情设定')
            .replace('{{BRIEF}}', html.escape(plan['brief']))
            .replace('{{LOCK}}', html.escape(plan['design_lock']))
            .replace('{{PALETTE}}', html.escape(plan['palette']))
            .replace('{{PROPORTION}}', html.escape(plan['proportion_label']))
            .replace('{{TURN}}', uri(a.plan.parent / turn['output']))
            .replace('{{EXPR}}', uri(a.plan.parent / expr['output'])))
    (a.out / 'character-sheet.html').write_text(page, encoding='utf-8')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
           '<rect width="1800" height="1400" fill="#e8e4dc"/>',
           '<g id="frame"><rect x="46" y="46" width="1708" height="1308" fill="none" stroke="#20231f" stroke-width="2"/></g>',
           '<g id="typography" font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#20231f">',
           '<text x="82" y="136" font-size="52">角色三视图 / 六表情设定</text>',
           f'<text x="82" y="180" font-size="19" fill="#61675d">{html.escape(plan["proportion_label"])} · {html.escape(plan["palette"])}</text>',
           '</g>',
           f'<g id="turnaround"><image x="82" y="246" width="1030" height="772" href="{uri(a.plan.parent / turn["output"])}"/><text x="82" y="1052" font-size="20" font-family="sans-serif">01 / 正 · 侧 · 背三视图</text><text x="82" y="1078" font-size="14" fill="#6a7065" font-family="sans-serif">同一尺度 · 同一眼线/肩线/腰线 · 正交视角</text></g>',
           f'<g id="expressions"><image x="1142" y="246" width="548" height="411" href="{uri(a.plan.parent / expr["output"])}"/><text x="1142" y="690" font-size="20" font-family="sans-serif">02 / 六表情设定</text></g>',
           '<g id="design-lock" font-family="sans-serif" fill="#31352e">',
           '<text x="1142" y="748" font-size="14" letter-spacing="2" fill="#9b5f3f">DESIGN LOCK / 造型锁</text>',
           f'<foreignObject x="1142" y="766" width="548" height="300"><div xmlns="http://www.w3.org/1999/xhtml" style="font:17px/1.65 sans-serif;color:#3d4239">{html.escape(plan["design_lock"])}</div></foreignObject>',
           '</g>',
           '<g id="footer" font-family="sans-serif" font-size="15" fill="#6a7065"><text x="82" y="1318">AI 概念设定稿 · 非工程三视图</text></g>',
           '</svg>']
    (a.out / 'character-sheet.svg').write_text('\n'.join(svg), encoding='utf-8')
    if a.png:
        chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit('HTML + SVG ready. PNG requires Chrome/Chromium; rerun with --chrome.')
        target = (a.out / 'character-sheet.png').resolve()
        with tempfile.TemporaryDirectory(prefix='character-chrome-') as temp:
            command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                       '--allow-file-access-from-files', f'--user-data-dir={temp}', '--window-size=1800,1400',
                       '--force-device-scale-factor=1', '--virtual-time-budget=6000',
                       f'--screenshot={target}', (a.out / 'character-sheet.html').resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=55)
            if result.returncode or not target.is_file():
                raise SystemExit('Chrome PNG failed; HTML + SVG retained.')
        if png_info(target)[:2] != (1800, 1400):
            raise SystemExit('Unexpected PNG dimensions')
    print(json.dumps({'out': str(a.out.resolve()), 'files': [f.name for f in a.out.iterdir() if f.is_file()]}, ensure_ascii=False))

if __name__ == '__main__':
    main()
