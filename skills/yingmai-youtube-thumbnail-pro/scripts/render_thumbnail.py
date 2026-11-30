#!/usr/bin/env python3
"""Render three exact 1280x720 thumbnails as HTML, editable SVG and PNG."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path
from audit_thumbnail import dimensions
from plan_thumbnail import digest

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
    bg = {j['id']: j for j in plan['backgrounds']}
    for job in plan['backgrounds']:
        path = a.plan.parent / job['output']
        dimensions(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed background: ' + job['id'])
    a.out.mkdir(parents=True, exist_ok=True)
    template = (Path(__file__).resolve().parents[1] / 'templates/thumbnail.html').read_text()
    layouts = {'v1-result': 'right', 'v2-loss': 'left', 'v3-list': 'right'}
    chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
    mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if not chrome and Path(mac).is_file():
        chrome = mac
    renders = []
    for concept in plan['concepts']:
        job = bg[concept['background']]
        source = a.plan.parent / job['output']
        layout = layouts.get(concept['id'], 'right')
        lines = concept['overlay'].splitlines()
        overlay_html = '<br>'.join(html.escape(x) for x in lines)
        page = (template
                .replace('{{LAYOUT}}', layout)
                .replace('{{BG}}', uri(source))
                .replace('{{ACCENT}}', concept['accent'])
                .replace('{{NUMBER}}', concept['number'])
                .replace('{{CHANNEL}}', html.escape(plan['channel']))
                .replace('{{OVERLAY}}', overlay_html)
                .replace('{{SUBLINE}}', html.escape(concept['subline']))
                .replace('{{TITLE}}', html.escape(concept['headline']))
                .replace('{{LABEL}}', html.escape(concept['label'])))
        html_name = f"{concept['id']}.html"
        (a.out / html_name).write_text(page, encoding='utf-8')
        font_size = 112 if max(len(x.replace(' ', '')) for x in lines) <= 5 else 96
        svg_lines, y0 = [], 452 - (len(lines) - 1) * font_size * .48
        text_x = 760 if layout == 'right' else 72
        for i, line in enumerate(lines):
            svg_lines.append(f'<text x="{text_x}" y="{round(y0 + i * font_size * .98)}" font-size="{font_size}" font-weight="700" fill="#F8F5EC">{html.escape(line)}</text>')
        x = 760 if layout == 'right' else 72
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<defs><linearGradient id="scrim" x1="{'0' if layout == 'right' else '1'}" y1="0" x2="{'1' if layout == 'right' else '0'}" y2="0"><stop offset="0" stop-color="#101214" stop-opacity="0"/><stop offset=".35" stop-color="#101214" stop-opacity=".75"/><stop offset="1" stop-color="#101214" stop-opacity=".97"/></linearGradient></defs>
<g id="background"><image x="0" y="0" width="1280" height="720" href="{uri(source)}"/><rect x="0" y="0" width="1280" height="720" fill="url(#scrim)"/></g>
<g id="chrome" font-family="PingFang SC,Noto Sans SC,sans-serif" fill="#F8F5EC">
<text x="{x}" y="80" font-size="18" letter-spacing="4">{html.escape(plan['channel']).upper()}</text>
<text x="{1080 if layout == 'right' else 72}" y="690" font-size="16" letter-spacing="2">{html.escape(concept['label'])}</text>
</g>
<g id="typography" font-family="PingFang SC,Noto Sans SC,sans-serif" fill="#F8F5EC">{''.join(svg_lines)}</g>
<g id="accent"><rect x="{x}" y="510" width="96" height="10" fill="{concept['accent']}"/><text x="{x}" y="574" font-family="PingFang SC,Noto Sans SC,sans-serif" font-size="26" fill="{concept['accent']}">{html.escape(concept['subline'])}</text></g>
<g id="number"><text x="{1180 if layout == 'right' else 1180}" y="140" text-anchor="end" font-family="Georgia,serif" font-size="104" fill="{concept['accent']}" opacity=".9">{concept['number']}</text></g>
</svg>'''
        (a.out / f"{concept['id']}.svg").write_text(svg, encoding='utf-8')
        png_name = f"{concept['id']}.png"
        if a.png:
            if not chrome:
                raise SystemExit('PNG requested but Chrome/Chromium is unavailable.')
            target = (a.out / png_name).resolve()
            with tempfile.TemporaryDirectory(prefix='thumb-chrome-') as temp:
                command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                           '--allow-file-access-from-files', f'--user-data-dir={temp}', '--window-size=1280,720',
                           '--force-device-scale-factor=1', '--virtual-time-budget=4000',
                           f'--screenshot={target}', (a.out / html_name).resolve().as_uri()]
                result = subprocess.run(command, capture_output=True, timeout=55)
                if result.returncode or not target.is_file():
                    raise SystemExit('Chrome PNG failed for ' + concept['id'])
            if dimensions(target) != (1280, 720):
                raise SystemExit('Unexpected render dimensions')
        renders.append({'id': concept['id'], 'file': png_name if a.png else f"{concept['id']}.svg",
                        'png': png_name if a.png else None, 'svg': f"{concept['id']}.svg",
                        'html': html_name, 'safe_margin': 64,
                        'sha256': digest(a.out / png_name) if a.png else None,
                        'review': None})
    asset_rows = []
    for concept in plan['concepts']:
        image_name = f"{concept['id']}.png" if a.png else f"{concept['id']}.svg"
        asset_rows.append({
            'src': uri(a.out / image_name),
            'label': concept['label'],
            'number': concept['number'],
            'score': concept['ctr']['total'],
            'overlay': concept['overlay'].replace('\n', ' / '),
        })
    preview = '''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CTR Thumbnail Preview</title>
<style>
:root{--bg:#0b0d0c;--ink:#f3efe5;--muted:#9ca59b;--line:#343a35;--accent:#ffd447}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:"PingFang SC","Noto Sans SC",sans-serif}
main{width:min(1180px,94vw);margin:0 auto;padding:42px 0 54px}h1{font-family:"Songti SC",Georgia,serif;font-size:clamp(26px,4vw,44px);font-weight:500;margin:0 0 8px}
.sub{color:var(--muted);font-size:14px;line-height:1.7;margin:0 0 24px}.sub kbd{border:1px solid var(--line);padding:2px 6px;color:var(--ink)}
.stage{border:1px solid var(--line);background:#000;line-height:0}.stage img{width:100%;height:auto;display:block}
.rail{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:14px}
.rail button{border:1px solid var(--line);background:#111513;color:var(--ink);padding:0;text-align:left;cursor:pointer;overflow:hidden;font-family:inherit}
.rail button.active{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}.rail img{width:100%;height:auto;display:block}
.rail span{display:flex;justify-content:space-between;gap:8px;padding:9px 11px;font-size:11px;color:var(--muted)}
.rail b{color:var(--ink);font-weight:600}.meta{display:flex;justify-content:space-between;gap:18px;margin-top:12px;font-size:12px;color:var(--muted)}
@media(max-width:720px){main{padding:24px 0}.rail{grid-template-columns:1fr}.meta{flex-direction:column}}
</style></head><body><main>
<h1>CTR Thumbnail Preview</h1>
<p class="sub">按 <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> 切换概念，或点击下方缩略图。每张均为 1280×720，文字由 HTML 排版。</p>
<div class="stage"><img id="stage" alt="thumbnail preview"></div>
<div class="rail" id="rail"></div>
<div class="meta"><span id="meta-label"></span><span>1280×720 · 16:9</span></div>
</main>
<script>
const assets = __ASSETS__;
const stage = document.getElementById('stage'), rail = document.getElementById('rail'), label = document.getElementById('meta-label');
assets.forEach((a, i) => {
  const b = document.createElement('button');
  b.type = 'button'; b.dataset.index = i;
  b.innerHTML = `<img src="${a.src}" alt="${a.label}"><span><b>${a.number} ${a.label}</b><em>CTR ${a.score}</em></span>`;
  b.addEventListener('click', () => show(i));
  rail.appendChild(b);
});
function show(i) {
  const a = assets[i]; if (!a) return;
  stage.src = a.src; stage.alt = a.label;
  label.textContent = `${a.number} ${a.label} · ${a.overlay}`;
  [...rail.children].forEach((b, j) => b.classList.toggle('active', j === i));
  history.replaceState(null, '', '#' + (i + 1));
}
document.addEventListener('keydown', e => {
  if (['1','2','3'].includes(e.key)) { e.preventDefault(); show(Number(e.key) - 1); }
});
const hash = Number(location.hash.replace('#',''));
show(Number.isInteger(hash) && hash >= 1 && hash <= 3 ? hash - 1 : 0);
</script></body></html>'''
    preview = preview.replace('__ASSETS__', json.dumps(asset_rows, ensure_ascii=False))
    (a.out / 'preview.html').write_text(preview, encoding='utf-8')
    (a.out / 'renders.json').write_text(json.dumps(renders, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'out': str(a.out.resolve()), 'renders': len(renders), 'size': [1280, 720],
                      'files': sorted(f.name for f in a.out.iterdir() if f.is_file())}, ensure_ascii=False))

if __name__ == '__main__':
    main()
