#!/usr/bin/env python3
"""Render a three-size campaign pack, square social card and calendar card."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path
from holiday_gateway import dimensions
from plan_holiday import digest

def uri(path: Path) -> str:
    b = path.read_bytes()
    mime = 'image/png' if b.startswith(b'\x89PNG') else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(b).decode()

def chrome_path(explicit=None):
    chrome = explicit or shutil.which('google-chrome') or shutil.which('chromium')
    mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if not chrome and Path(mac).is_file():
        chrome = mac
    return chrome

def screenshot(chrome, page: Path, target: Path, w: int, h: int) -> None:
    if not chrome:
        raise SystemExit('PNG requires Chrome/Chromium; HTML/SVG retained.')
    with tempfile.TemporaryDirectory(prefix='holiday-chrome-') as temp:
        command = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                   '--allow-file-access-from-files', f'--user-data-dir={temp}', f'--window-size={w},{h}',
                   '--force-device-scale-factor=1', '--virtual-time-budget=5000',
                   f'--screenshot={target}', page.resolve().as_uri()]
        result = subprocess.run(command, capture_output=True, timeout=55)
        if result.returncode or not target.is_file():
            raise SystemExit('Chrome PNG failed: ' + page.name)
    if dimensions(target) != (w, h):
        raise SystemExit(f'Unexpected PNG size for {page.name}: {dimensions(target)}')

def svg_for(size: dict, image_uri: str, campaign: dict, copy: dict, phase: dict) -> str:
    w, h, safe = size['w'], size['h'], size['safe']
    p0, p1, p2 = campaign['palette'][:3]
    e = html.escape
    if size['id'] == 'story-9x16':
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="{p2}"/><image x="0" y="0" width="{w}" height="{int(h*.62)}" preserveAspectRatio="xMidYMid slice" href="{image_uri}"/>
<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{p0}"><text x="{safe}" y="80" font-size="18" letter-spacing="5">{e(campaign['brand']).upper()}</text>
<text x="{safe}" y="{int(h*.62)+100}" font-size="15" letter-spacing="4" fill="{p1}">{e(phase['label'])} / {e(campaign['campaign'])}</text>
<text x="{safe}" y="{int(h*.62)+240}" font-size="92" font-weight="700">{e(copy['headline'])}</text>
<text x="{safe}" y="{int(h*.62)+310}" font-size="28" fill="{p0}">{e(copy['subline'])}</text>
<rect x="{safe}" y="{int(h*.62)+390}" width="340" height="86" rx="43" fill="{p0}"/><text x="{safe+170}" y="{int(h*.62)+445}" text-anchor="middle" font-size="26" fill="{p2}">{e(copy['cta'])}</text>
<text x="{safe}" y="{h-70}" font-size="15" fill="{p0}" opacity=".65">{e(campaign['date'])} · {e(campaign['product'])}</text></g></svg>'''
    if size['id'] == 'banner-16x9':
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="{p2}"/><image x="{int(w*.44)}" y="0" width="{int(w*.56)}" height="{h}" preserveAspectRatio="xMidYMid slice" href="{image_uri}"/>
<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{p0}"><text x="{safe}" y="100" font-size="18" letter-spacing="5">{e(campaign['brand']).upper()}</text>
<text x="{safe}" y="250" font-size="17" letter-spacing="4" fill="{p1}">{e(phase['label'])} / {e(campaign['campaign'])}</text>
<text x="{safe}" y="470" font-size="112" font-weight="700">{e(copy['headline'])}</text>
<text x="{safe}" y="550" font-size="28">{e(copy['subline'])}</text>
<rect x="{safe}" y="640" width="330" height="82" rx="41" fill="{p0}"/><text x="{safe+165}" y="692" text-anchor="middle" font-size="25" fill="{p2}">{e(copy['cta'])}</text>
<text x="{safe}" y="{h-70}" font-size="15" opacity=".65">{e(campaign['date'])} · {e(campaign['product'])}</text></g></svg>'''
    if size['id'] == 'square-1x1':
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<image x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="{image_uri}"/><rect width="{w}" height="{h}" fill="{p0}" opacity=".42"/>
<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{p2}" text-anchor="middle"><text x="{w/2}" y="126" font-size="18" letter-spacing="5">{e(campaign['brand']).upper()}</text>
<text x="{w/2}" y="480" font-size="92" font-weight="700">{e(copy['headline'])}</text><text x="{w/2}" y="548" font-size="27">{e(copy['subline'])}</text>
<rect x="{w/2-170}" y="620" width="340" height="82" rx="41" fill="{p2}"/><text x="{w/2}" y="672" font-size="25" fill="{p0}">{e(copy['cta'])}</text>
<text x="{w/2}" y="{h-70}" font-size="15" opacity=".8">{e(phase['label'])} · {e(campaign['date'])}</text></g></svg>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<image x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="{image_uri}"/>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset=".35" stop-color="{p0}" stop-opacity="0"/><stop offset="1" stop-color="{p0}" stop-opacity=".88"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>
<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{p2}"><text x="{safe}" y="92" font-size="18" letter-spacing="5">{e(campaign['brand']).upper()}</text>
<text x="{safe}" y="{h-430}" font-size="16" letter-spacing="4" fill="{p1}">{e(phase['label'])} / {e(campaign['campaign'])}</text>
<text x="{safe}" y="{h-300}" font-size="108" font-weight="700">{e(copy['headline'])}</text>
<text x="{safe}" y="{h-232}" font-size="28">{e(copy['subline'])}</text>
<rect x="{safe}" y="{h-170}" width="330" height="82" rx="41" fill="{p2}"/><text x="{safe+165}" y="{h-118}" text-anchor="middle" font-size="25" fill="{p0}">{e(copy['cta'])}</text>
<text x="{w-safe}" y="{h-70}" text-anchor="end" font-size="14" opacity=".8">{e(campaign['date'])}</text></g></svg>'''

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--png', action='store_true')
    p.add_argument('--chrome')
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    campaign = plan['campaign']
    backgrounds = {j['id']: j for j in plan['backgrounds']}
    for job in plan['backgrounds']:
        path = a.plan.parent / job['output']
        dimensions(path)
        if job['state'] != 'succeeded' or digest(path) != job.get('sha256'):
            p.error('Missing or changed key visual: ' + job['id'])
    a.out.mkdir(parents=True, exist_ok=True)
    chrome = chrome_path(a.chrome)
    template = (Path(__file__).resolve().parents[1] / 'templates/holiday.html').read_text()
    phase = next(x for x in plan['phases'] if x['id'] == 'peak')
    copy = campaign['copy']['peak']
    renders = []
    for size in plan['sizes']:
        if size['id'] == 'square-1x1':
            job = backgrounds['secondary']
            phase_for = {'label': '预热'}
            copy_for = campaign['copy'].get('secondary') or campaign['copy']['warmup']
            campaign_label = campaign.get('secondary') or campaign['campaign']
        else:
            job = backgrounds['hero']
            phase_for, copy_for = phase, copy
            campaign_label = campaign['campaign']
        source = a.plan.parent / job['output']
        page = (template
            .replace('{{W}}', str(size['w'])).replace('{{H}}', str(size['h']))
            .replace('{{SAFE}}', str(size['safe']))
            .replace('{{CLASS}}', 'p3x4' if size['id'] == 'feed-3x4' else 'p9x16' if size['id'] == 'story-9x16' else 'p16x9' if size['id'] == 'banner-16x9' else 'p1x1')
            .replace('{{IMAGE}}', uri(source))
            .replace('{{BRAND}}', html.escape(campaign['brand']))
            .replace('{{CAMPAIGN}}', html.escape(campaign_label))
            .replace('{{PHASE}}', html.escape(phase_for['label']))
            .replace('{{DATE}}', campaign['date'])
            .replace('{{PRODUCT}}', html.escape(campaign['product']))
            .replace('{{HEADLINE}}', html.escape(copy_for['headline']))
            .replace('{{SUBLINE}}', html.escape(copy_for['subline']))
            .replace('{{CTA}}', html.escape(copy_for['cta']))
            .replace('{{P0}}', campaign['palette'][0]).replace('{{P1}}', campaign['palette'][1]).replace('{{P2}}', campaign['palette'][2]))
        html_name = f"{size['id']}.html"
        (a.out / html_name).write_text(page, encoding='utf-8')
        svg = svg_for(size, uri(source), campaign, copy_for, phase_for)
        (a.out / f"{size['id']}.svg").write_text(svg, encoding='utf-8')
        png_name = f"{size['id']}.png"
        if a.png:
            screenshot(chrome, a.out / html_name, (a.out / png_name).resolve(), size['w'], size['h'])
        renders.append({'id': size['id'], 'file': png_name, 'w': size['w'], 'h': size['h'], 'safe': size['safe'],
                        'sha256': digest(a.out / png_name) if a.png else None, 'review': None,
                        'headline': copy_for['headline'], 'cta': copy_for['cta']})
    (a.out / 'renders.json').write_text(json.dumps(renders, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # Calendar card
    cal_template = (Path(__file__).resolve().parents[1] / 'templates/calendar.html').read_text()
    by_season = {'春': [], '夏': [], '秋': [], '冬': []}
    for item in plan['calendar']:
        month = int(item['date'][5:7])
        season = '春' if month in (2, 3, 4) else '夏' if month in (5, 6, 7) else '秋' if month in (8, 9, 10) else '冬'
        by_season[season].append(item)
    season_html = ''
    for season, items in by_season.items():
        rows = ''.join(f'<li><time>{x["date"][5:]}</time><span>{html.escape(x["name"])}</span><small>{html.escape(x["note"])}</small></li>' for x in items)
        season_html += f'<div class="season"><h2>{season}</h2><ul>{rows}</ul></div>'
    phases_html = ''.join(f'<div class="phase"><small>{html.escape(p["label"])}</small><strong>{html.escape(p["start"])} → {html.escape(p["end"])}</strong><p>{html.escape(p["focus"])}</p></div>' for p in plan['phases'])
    cal_page = (cal_template.replace('{{YEAR}}', str(campaign['year'])).replace('{{BRAND}}', html.escape(campaign['brand']))
                .replace('{{CAMPAIGN}}', html.escape(campaign['campaign'])).replace('{{SEASONS}}', season_html)
                .replace('{{PHASES}}', phases_html)
                .replace('{{P0}}', campaign['palette'][0]).replace('{{P1}}', campaign['palette'][1]).replace('{{P2}}', campaign['palette'][2]))
    (a.out / 'calendar-card.html').write_text(cal_page, encoding='utf-8')
    if a.png:
        screenshot(chrome, a.out / 'calendar-card.html', (a.out / 'calendar-card.png').resolve(), 1080, 1440)
    # Showcase
    showcase = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">
<rect width="1800" height="1400" fill="{campaign['palette'][2]}"/><rect x="46" y="46" width="1708" height="1308" fill="none" stroke="{campaign['palette'][0]}" stroke-width="2"/>
<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="{campaign['palette'][0]}"><text x="80" y="102" font-size="16" letter-spacing="4">YINGMAI / HOLIDAY CAMPAIGN KIT</text>
<text x="80" y="174" font-size="54">{html.escape(campaign['brand'])} · {html.escape(campaign['campaign'])}</text>
<text x="80" y="212" font-size="19" opacity=".65">{html.escape(campaign['tone'])} · 3 尺寸 + 方形 + 全年日历</text></g>'''
    positions = {'feed-3x4': (80, 270, 360, 480), 'story-9x16': (500, 270, 300, 533), 'banner-16x9': (840, 270, 600, 338), 'square-1x1': (840, 660, 360, 360)}
    for render in renders:
        x, y, w, h = positions[render['id']]
        showcase += f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="{uri(a.out / render["file"])}"/><text x="{x}" y="{y+h+24}" font-family="sans-serif" font-size="14" fill="{campaign["palette"][0]}">{render["w"]}×{render["h"]}</text>'
    showcase += f'<image x="1240" y="660" width="480" height="640" preserveAspectRatio="xMidYMid meet" href="{uri(a.out / "calendar-card.png")}"/>'
    showcase += f'<g font-family="sans-serif" fill="{campaign["palette"][0]}"><text x="840" y="1060" font-size="14">PREHEAT / PEAK / RETURN</text><text x="840" y="1092" font-size="18">{html.escape(campaign["phases"][0]["start"])} → {html.escape(campaign["phases"][2]["end"])}</text><text x="80" y="1300" font-size="14" opacity=".65">农历节日与平台机制需发布前确认 · 影脉科技 Harvey AI 工坊</text></g></svg>'
    (a.out / 'holiday-showcase.svg').write_text(showcase, encoding='utf-8')
    if a.png:
        (a.out / 'holiday-showcase.html').write_text(f'<!doctype html><html><body style="margin:0"><img src="holiday-showcase.svg" width="1800" height="1400"></body></html>', encoding='utf-8')
        screenshot(chrome, a.out / 'holiday-showcase.html', (a.out / 'holiday-showcase.png').resolve(), 1800, 1400)
    print(json.dumps({'out': str(a.out.resolve()), 'renders': len(renders), 'calendar_items': len(plan['calendar']),
                      'files': sorted(f.name for f in a.out.iterdir() if f.is_file())}, ensure_ascii=False))

if __name__ == '__main__':
    main()
