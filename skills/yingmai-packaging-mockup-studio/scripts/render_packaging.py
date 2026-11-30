#!/usr/bin/env python3
"""Generate a mm-accurate dieline SVG, structure sheet and optional photoreal showcase PNG."""
from __future__ import annotations
import argparse, base64, html, json, math, shutil, subprocess, tempfile
from pathlib import Path
from packaging_gateway import dimensions
from plan_packaging import digest

def uri(path: Path) -> str:
    b = path.read_bytes()
    mime = 'image/png' if b.startswith(b'\x89PNG') else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(b).decode()

def build_dieline(structure: dict) -> str:
    W = structure['canvas_mm']['W']
    H = structure['canvas_mm']['H']
    bleed = structure['bleed_mm']
    safe = structure['safe_mm']
    flap = structure['flap_mm']
    glue = structure['glue_mm']
    p0, p1 = structure['palette'][0], structure['palette'][1]
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" data-unit="mm" data-kind="yingmai-concept-dieline">
<title>Concept folding-carton dieline — {html.escape(structure['product'])}</title>
<desc>Solid lines cut, dashed lines fold. Concept only; printer must verify tooling and crease compensation.</desc>
<g id="bleed"><rect x="0" y="0" width="{W}" height="{H}" fill="#f4efe5"/><rect x="{bleed}" y="{bleed}" width="{W-2*bleed}" height="{H-2*bleed}" fill="none" stroke="#c9bda9" stroke-width="0.25" stroke-dasharray="3 2"/></g>
<g id="glue" data-mm="{glue}"><rect x="{bleed}" y="{bleed+flap}" width="{glue}" height="{structure['outer_mm']['H']}" fill="{p1}" opacity=".16"/><path d="M {bleed} {bleed+flap} L {bleed+glue} {bleed+flap} L {bleed+glue} {bleed+flap+structure['outer_mm']['H']} L {bleed} {bleed+flap+structure['outer_mm']['H']} Z" fill="none" stroke="#222" stroke-width="0.35"/><text x="{bleed+glue/2}" y="{bleed+flap+structure['outer_mm']['H']/2}" transform="rotate(-90 {bleed+glue/2} {bleed+flap+structure['outer_mm']['H']/2})" text-anchor="middle" font-size="2.6" font-family="Arial">GLUE {glue}mm</text></g>
<g id="panels" font-family="Arial, sans-serif">''']
    for index, panel in enumerate(structure['panels']):
        tint = p0 if index % 2 == 0 else '#ffffff'
        parts.append(f'''<g data-panel="{panel['name']}" data-x-mm="{panel['x']}" data-y-mm="{panel['y']}" data-w-mm="{panel['w']}" data-h-mm="{panel['h']}">
<rect x="{panel['x']}" y="{panel['y']}" width="{panel['w']}" height="{panel['h']}" fill="{tint}" fill-opacity=".10"/>
<rect x="{panel['x']}" y="{panel['y']}" width="{panel['w']}" height="{panel['h']}" fill="none" stroke="#1d1f1b" stroke-width="0.4"/>
<rect x="{panel['x']+safe}" y="{panel['y']+safe}" width="{max(0,panel['w']-2*safe)}" height="{max(0,panel['h']-2*safe)}" fill="none" stroke="{p1}" stroke-width="0.25" stroke-dasharray="2 2"/>
<text x="{panel['x']+panel['w']/2}" y="{panel['y']+panel['h']/2-1.5}" text-anchor="middle" font-size="4.2" fill="#252822">{html.escape(panel['name'].upper())}</text>
<text x="{panel['x']+panel['w']/2}" y="{panel['y']+panel['h']/2+3}" text-anchor="middle" font-size="2.6" fill="#6e7168">{panel['w']:.1f} × {panel['h']:.1f} mm</text>
</g>''')
    parts.append('</g><g id="folds" stroke="#b44a32" stroke-width="0.3" stroke-dasharray="4 2">')
    boundaries = sorted({p['x'] for p in structure['panels']} | {p['x'] + p['w'] for p in structure['panels']})
    for x in boundaries:
        parts.append(f'<line x1="{x}" y1="{bleed}" x2="{x}" y2="{H-bleed}"/>')
    parts.append(f'<line x1="{bleed}" y1="{bleed+flap}" x2="{W-bleed}" y2="{bleed+flap}"/>')
    parts.append(f'<line x1="{bleed}" y1="{bleed+flap+structure["outer_mm"]["H"]}" x2="{W-bleed}" y2="{bleed+flap+structure["outer_mm"]["H"]}"/>')
    parts.append('</g><g id="flaps" stroke="#1d1f1b" stroke-width="0.4" fill="none">')
    x_start, x_end = structure['panels'][0]['x'], structure['panels'][-1]['x'] + structure['panels'][-1]['w']
    parts.append(f'<path d="M {x_start} {bleed+flap} L {x_start+2} {bleed} L {x_end-2} {bleed} L {x_end} {bleed+flap}"/>')
    parts.append(f'<path d="M {x_start} {bleed+flap+structure["outer_mm"]["H"]} L {x_start+2} {H-bleed} L {x_end-2} {H-bleed} L {x_end} {bleed+flap+structure["outer_mm"]["H"]}"/>')
    parts.append('</g>')
    parts.append(f'<g id="info" font-family="Arial, sans-serif" fill="#1d1f1b"><text x="{bleed}" y="{H-bleed+2.3}" font-size="2.3">CONCEPT DIELINE · NOT FOR PRODUCTION · {W:.1f} × {H:.1f} mm · bleed {bleed} mm · safe {safe} mm</text></g>')
    parts.append('</svg>')
    return '\n'.join(parts)

def svg_data_uri(svg: str) -> str:
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--svg-only', action='store_true')
    p.add_argument('--png', action='store_true')
    p.add_argument('--chrome')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    structure = plan['structure']
    a.out.mkdir(parents=True, exist_ok=True)
    dieline = build_dieline(structure)
    (a.out / 'dieline.svg').write_text(dieline, encoding='utf-8')
    if a.svg_only:
        print(json.dumps({'out': str(a.out.resolve()), 'dieline': str((a.out / 'dieline.svg').resolve()),
                          'unit': 'mm', 'canvas_mm': structure['canvas_mm']}, ensure_ascii=False))
        return
    for job in plan['jobs']:
        path = a.plan.parent / job['output']
        dimensions(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed mockup: ' + job['id'])
    hero = next(j for j in plan['jobs'] if j['id'] == 'hero')
    detail = next(j for j in plan['jobs'] if j['id'] == 'detail')
    panels = ''.join(f'<div class="panel"><span>{i+1:02d}</span><strong>{html.escape(p["name"].upper())}</strong><small>{p["w"]:.1f} × {p["h"]:.1f} mm</small></div>' for i, p in enumerate(structure['panels']))
    template = (Path(__file__).resolve().parents[1] / 'templates/packaging.html').read_text()
    page = (template
            .replace('{{PRODUCT}}', html.escape(structure['product']))
            .replace('{{STRUCTURE}}', html.escape(structure['structure_label']))
            .replace('{{MATERIAL}}', html.escape(structure['material']))
            .replace('{{FINISH}}', html.escape(structure['finish']))
            .replace('{{INNER}}', f"{structure['inner_mm']['L']} × {structure['inner_mm']['W']} × {structure['inner_mm']['H']}")
            .replace('{{OUTER}}', f"{structure['outer_mm']['L']} × {structure['outer_mm']['W']} × {structure['outer_mm']['H']}")
            .replace('{{DIELINE_W}}', f"{structure['canvas_mm']['W']:.1f}")
            .replace('{{DIELINE_H}}', f"{structure['canvas_mm']['H']:.1f}")
            .replace('{{BLEED}}', str(structure['bleed_mm']))
            .replace('{{SAFE}}', str(structure['safe_mm']))
            .replace('{{PANELS}}', panels)
            .replace('{{HERO}}', uri(a.plan.parent / hero['output']))
            .replace('{{DETAIL}}', uri(a.plan.parent / detail['output']))
            .replace('{{DIELINE}}', svg_data_uri(dieline))
            .replace('{{PALETTE0}}', structure['palette'][0])
            .replace('{{PALETTE1}}', structure['palette'][1]))
    (a.out / 'packaging-proposal.html').write_text(page, encoding='utf-8')
    W, H = structure['canvas_mm']['W'], structure['canvas_mm']['H']
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">
<rect width="1800" height="1400" fill="#ece7dd"/><rect x="46" y="46" width="1708" height="1308" fill="none" stroke="#20231f" stroke-width="2"/>
<g id="typography" font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#20231f">
<text x="82" y="104" font-size="16" letter-spacing="4">YINGMAI / PACKAGING STRUCTURE</text>
<text x="82" y="174" font-size="54">结构、刀版与实景样机，一次对齐。</text>
<text x="82" y="212" font-size="19" fill="#60665c">{html.escape(structure['product'])} · {html.escape(structure['structure_label'])} · {structure['outer_mm']['L']}×{structure['outer_mm']['W']}×{structure['outer_mm']['H']} mm</text>
</g>
<g id="hero"><image x="82" y="252" width="470" height="588" href="{uri(a.plan.parent / hero['output'])}"/><text x="82" y="870" font-size="18" font-family="sans-serif">01 / 陈列主视觉</text></g>
<g id="detail"><image x="576" y="252" width="470" height="588" href="{uri(a.plan.parent / detail['output'])}"/><text x="576" y="870" font-size="18" font-family="sans-serif">02 / 材质与开盒细节</text></g>
<g id="dieline"><rect x="1074" y="252" width="644" height="500" fill="#f7f3eb" stroke="#c9c0b2"/><image x="1094" y="272" width="604" height="460" preserveAspectRatio="xMidYMid meet" href="{svg_data_uri(dieline)}"/><text x="1074" y="790" font-size="18" font-family="sans-serif">03 / 概念刀版 · {W:.1f}×{H:.1f} mm</text></g>
<g id="specs" font-family="sans-serif" fill="#31362d">
<text x="82" y="946" font-size="15" letter-spacing="2" fill="#9b5f3f">SPECIFICATION</text>
<text x="82" y="986" font-size="20">内尺寸 {structure['inner_mm']['L']}×{structure['inner_mm']['W']}×{structure['inner_mm']['H']} mm</text>
<text x="82" y="1024" font-size="20">外尺寸 {structure['outer_mm']['L']}×{structure['outer_mm']['W']}×{structure['outer_mm']['H']} mm</text>
<text x="82" y="1062" font-size="20">出血 {structure['bleed_mm']} mm · 安全区 {structure['safe_mm']} mm · 粘口 {structure['glue_mm']} mm · 插舌 {structure['flap_mm']} mm</text>
<text x="82" y="1100" font-size="20">{html.escape(structure['material'])}</text>
<text x="82" y="1138" font-size="20">{html.escape(structure['finish'])}</text>
<text x="82" y="1260" font-size="15" fill="#6a7065">概念结构稿 · 非印厂认证刀版 · 正式生产前需复核纸张纹向、模切补偿、糊盒与运输测试</text>
</g>
<g id="panel-note" font-family="sans-serif" fill="#31362d"><text x="1074" y="946" font-size="15" letter-spacing="2" fill="#9b5f3f">PANEL ORDER</text>
<text x="1074" y="986" font-size="20">{' · '.join(html.escape(p['name']) for p in structure['panels'])}</text>
<text x="1074" y="1024" font-size="17" fill="#6a7065">切线与折线分层；SVG 以毫米为单位，可编辑文字与版式。</text>
</g></svg>'''
    (a.out / 'packaging-showcase.svg').write_text(svg, encoding='utf-8')
    if a.png:
        chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit('HTML + SVG ready. PNG requires Chrome/Chromium.')
        target = (a.out / 'packaging-proposal.png').resolve()
        with tempfile.TemporaryDirectory(prefix='pack-chrome-') as temp:
            command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                       '--allow-file-access-from-files', f'--user-data-dir={temp}', '--window-size=1800,1400',
                       '--force-device-scale-factor=1', '--virtual-time-budget=5000',
                       f'--screenshot={target}', (a.out / 'packaging-proposal.html').resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=55)
            if result.returncode or not target.is_file():
                raise SystemExit('Chrome PNG failed.')
        if dimensions(target) != (1800, 1400):
            raise SystemExit('Unexpected PNG dimensions')
    print(json.dumps({'out': str(a.out.resolve()), 'dieline': 'dieline.svg', 'unit': 'mm',
                      'files': sorted(f.name for f in a.out.iterdir() if f.is_file())}, ensure_ascii=False))

if __name__ == '__main__':
    main()
