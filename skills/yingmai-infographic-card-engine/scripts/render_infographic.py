#!/usr/bin/env python3
"""Render a 1200px-wide long infographic to HTML, editable SVG and exact PNG."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path
from urllib.parse import urlparse
from infographic_gateway import dimensions
from plan_infographic import digest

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
    layout = plan['layout']
    ledger = plan['ledger']
    assets = {j['id']: j for j in plan['backgrounds']}
    for job in plan['backgrounds']:
        path = a.plan.parent / job['output']
        dimensions(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed illustration: ' + job['id'])
    a.out.mkdir(parents=True, exist_ok=True)
    tone = layout['tone']
    accent = layout['accent']
    sections = layout['sections']
    total_h = 340 + sum(s['height'] for s in sections) + 200
    fact_map = {f['id']: f for f in ledger['facts']}
    hero = sections[0]
    context = sections[1]
    mechanism = sections[2]
    actions = sections[3]
    sources = sections[4]
    mech_cards = ''.join(f'''<article class="mcard"><span>{i+1:02d}</span><h3>{html.escape(x['title'])}</h3><p>{html.escape(x['claim'])}</p><strong>{html.escape(x['value'] or '—')}</strong><small>{html.escape(x['source'])}</small></article>''' for i, x in enumerate(mechanism['items']))
    action_rows = ''.join(f'''<li><span>{i+1:02d}</span><div><strong>{html.escape(x['title'])}</strong><p>{html.escape(x['claim'])}</p></div><small>{html.escape(x['source'])}</small></li>''' for i, x in enumerate(actions['items']))
    source_rows = ''.join(f'''<li><span>{f['id']}</span><p>{html.escape(f['claim'])}</p><small>{html.escape(f['source'])}</small></li>''' for f in ledger['facts'])
    domains = sorted({urlparse(u).netloc for u in ledger.get('source_urls', []) if urlparse(u).netloc})
    urls = ''.join(f'<li>{html.escape(d)}</li>' for d in domains)
    hero_img = uri(a.plan.parent / assets['hero-illustration']['output'])
    mech_img = uri(a.plan.parent / assets['mechanism-illustration']['output'])
    page_sections = f'''
<section class="hook" style="height:{hero['height']}px">
  <div class="hook-copy"><p class="kicker">{html.escape(hero['kicker'])}</p><div class="stat">{html.escape(hero['stat'])}</div>
  <h2>{html.escape(hero['title'])}</h2><p>{html.escape(hero['body'])}</p><div class="cite">来源：{html.escape(fact_map[hero['fact_ids'][0]]['source'])}</div></div>
  <figure><img src="{hero_img}" alt="编辑插画"><figcaption>ILLUSTRATION / 无字编辑插画</figcaption></figure>
</section>
<section class="context" style="height:{context['height']}px">
  <p class="kicker">{html.escape(context['kicker'])}</p><div class="ctx-grid"><h2>{html.escape(context['title'])}</h2><p>{html.escape(context['body'])}</p><div class="ctx-stat">{html.escape(context['stat'])}<small>来源台账中的证据条目</small></div></div>
</section>
<section class="mechanism" style="height:{mechanism['height']}px">
  <p class="kicker">{html.escape(mechanism['kicker'])}</p><div class="mech-head"><h2>{html.escape(mechanism['title'])}</h2><p>{html.escape(mechanism['body'])}</p></div>
  <div class="mech-grid"><div class="mcards">{mech_cards}</div><figure class="mech-art"><img src="{mech_img}" alt="机制隐喻插画"></figure></div>
</section>
<section class="actions" style="height:{actions['height']}px">
  <p class="kicker">{html.escape(actions['kicker'])}</p><div class="act-head"><h2>{html.escape(actions['title'])}</h2><p>{html.escape(actions['body'])}</p></div><ol>{action_rows}</ol>
</section>
<section class="sources" style="height:{sources['height']}px">
  <p class="kicker">{html.escape(sources['kicker'])}</p><div class="src-head"><h2>{html.escape(sources['title'])}</h2><p>{html.escape(sources['body'])}</p><div class="ctx-stat">{html.escape(sources['stat'])}<small>全部数字均可回到下列条目</small></div></div>
  <div class="src-grid"><ol>{source_rows}</ol><div class="urls"><strong>来源域名</strong><ul>{urls}</ul><p>完整链接、口径、年份与人群见随附 source-notes.md；本图不是独立事实核查报告。</p></div></div>
</section>'''
    template = (Path(__file__).resolve().parents[1] / 'templates/infographic.html').read_text()
    page = (template
        .replace('{{TOPIC}}', html.escape(layout['brief']))
        .replace('{{AUDIENCE}}', html.escape(layout['audience']))
        .replace('{{HEIGHT}}', str(total_h))
        .replace('{{ACCENT}}', accent)
        .replace('{{GROUND}}', tone['ground'])
        .replace('{{INK}}', tone['ink'])
        .replace('{{MUTED}}', tone['muted'])
        .replace('{{SECTIONS}}', page_sections))
    (a.out / 'infographic.html').write_text(page, encoding='utf-8')
    shutil.copyfile(a.plan.parent / 'source-notes.md', a.out / 'source-notes.md')
    # Editable SVG with real text nodes.
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{total_h}" viewBox="0 0 1200 {total_h}">',
           f'<rect width="1200" height="{total_h}" fill="{tone["ground"]}"/>',
           f'<g id="header" font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{tone["ink"]}">',
           f'<text x="72" y="120" font-size="46">{html.escape(layout["brief"])}</text>',
           f'<text x="72" y="164" font-size="17" fill="{tone["muted"]}">受众：{html.escape(layout["audience"])} · 每条数字可溯源</text></g>']
    y = 380
    for sec in sections:
        svg.append(f'<g id="{sec["id"]}" font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{tone["ink"]}">')
        svg.append(f'<text x="72" y="{y+48}" font-size="14" fill="{accent}" letter-spacing="3">{html.escape(sec["kicker"])}</text>')
        svg.append(f'<text x="72" y="{y+100}" font-size="34">{html.escape(sec["title"])}</text>')
        svg.append(f'<foreignObject x="72" y="{y+124}" width="680" height="{min(180, sec["height"]-140)}"><div xmlns="http://www.w3.org/1999/xhtml" style="font:17px/1.7 sans-serif;color:{tone["ink"]}">{html.escape(sec["body"])}</div></foreignObject>')
        if sec['id'] == 'hook':
            svg.append(f'<text x="72" y="{y+400}" font-size="100" font-family="Georgia,serif" fill="{accent}">{html.escape(sec["stat"])}</text>')
            svg.append(f'<image x="760" y="{y+30}" width="360" height="560" preserveAspectRatio="xMidYMid slice" href="{hero_img}"/>')
        if sec['id'] == 'mechanism':
            for i, item in enumerate(sec['items']):
                x = 72 + i * 230
                svg.append(f'<g><rect x="{x}" y="{y+210}" width="210" height="300" fill="#ffffff" fill-opacity=".45" stroke="{tone["muted"]}"/><text x="{x+18}" y="{y+250}" font-size="13" fill="{accent}">{i+1:02d}</text><text x="{x+18}" y="{y+290}" font-size="18">{html.escape(item["title"])}</text><foreignObject x="{x+18}" y="{y+306}" width="174" height="130"><div xmlns="http://www.w3.org/1999/xhtml" style="font:14px/1.55 sans-serif">{html.escape(item["claim"])}</div></foreignObject><text x="{x+18}" y="{y+472}" font-size="22" fill="{accent}">{html.escape(item["value"] or "—")}</text></g>')
            svg.append(f'<image x="790" y="{y+210}" width="330" height="400" preserveAspectRatio="xMidYMid slice" href="{mech_img}"/>')
        if sec['id'] == 'actions':
            for i, item in enumerate(sec['items']):
                yy = y + 190 + i * 100
                svg.append(f'<g><line x1="72" y1="{yy}" x2="1128" y2="{yy}" stroke="{tone["muted"]}" stroke-opacity=".4"/><text x="72" y="{yy+34}" font-size="16" fill="{accent}">{i+1:02d}</text><text x="120" y="{yy+34}" font-size="20">{html.escape(item["title"])}</text><foreignObject x="320" y="{yy+10}" width="620" height="70"><div xmlns="http://www.w3.org/1999/xhtml" style="font:15px/1.5 sans-serif">{html.escape(item["claim"])}</div></foreignObject><text x="980" y="{yy+34}" font-size="12" fill="{tone["muted"]}">{html.escape(item["source"])}</text></g>')
        if sec['id'] == 'sources':
            for i, fact in enumerate(ledger['facts']):
                yy = y + 180 + i * 46
                svg.append(f'<text x="72" y="{yy}" font-size="13" fill="{accent}">{fact["id"]}</text><text x="120" y="{yy}" font-size="15">{html.escape(fact["claim"][:48])}</text><text x="850" y="{yy}" font-size="12" fill="{tone["muted"]}">{html.escape(fact["source"])}</text>')
        svg.append('</g>')
        y += sec['height']
    svg.append(f'<g id="footer" font-family="sans-serif" fill="{tone["muted"]}"><line x1="72" y1="{y+80}" x2="1128" y2="{y+80}" stroke="{tone["muted"]}"/><text x="72" y="{y+120}" font-size="13">来源与口径见上；不构成医疗、投资或法律建议。</text><text x="72" y="{y+170}" font-size="13">信息长图 · 1200 px</text></g></svg>')
    (a.out / 'infographic.svg').write_text('\n'.join(svg), encoding='utf-8')
    if a.png:
        chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit('HTML + SVG ready. PNG requires Chrome/Chromium.')
        target = (a.out / 'infographic.png').resolve()
        with tempfile.TemporaryDirectory(prefix='info-chrome-') as temp:
            command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                       '--allow-file-access-from-files', f'--user-data-dir={temp}', f'--window-size=1200,{total_h}',
                       '--force-device-scale-factor=1', '--virtual-time-budget=6000',
                       f'--screenshot={target}', (a.out / 'infographic.html').resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=75)
            if result.returncode or not target.is_file():
                raise SystemExit('Chrome PNG failed.')
        if dimensions(target) != (1200, total_h):
            raise SystemExit(f'Unexpected PNG dimensions: {dimensions(target)} vs (1200,{total_h})')
    print(json.dumps({'out': str(a.out.resolve()), 'size': [1200, total_h], 'files': sorted(f.name for f in a.out.iterdir() if f.is_file())}, ensure_ascii=False))

if __name__ == '__main__':
    main()
