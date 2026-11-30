#!/usr/bin/env python3
"""Build a phased holiday campaign plan, reference calendar and size matrix."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, re
from pathlib import Path

SOLAR_TERMS = [
    ('小寒', 1, 5), ('大寒', 1, 20), ('立春', 2, 4), ('雨水', 2, 19),
    ('惊蛰', 3, 6), ('春分', 3, 21), ('清明', 4, 5), ('谷雨', 4, 20),
    ('立夏', 5, 6), ('小满', 5, 21), ('芒种', 6, 6), ('夏至', 6, 21),
    ('小暑', 7, 7), ('大暑', 7, 23), ('立秋', 8, 8), ('处暑', 8, 23),
    ('白露', 9, 8), ('秋分', 9, 23), ('寒露', 10, 8), ('霜降', 10, 23),
    ('立冬', 11, 7), ('小雪', 11, 22), ('大雪', 12, 7), ('冬至', 12, 22),
]
COMMERCIAL = [
    ('元旦', 1, 1, '新年开箱/年度会员'), ('年货节', 1, 15, '礼盒/囤货'),
    ('情人节', 2, 14, '礼物/双人场景'), ('女王节', 3, 8, '悦己/礼赠'),
    ('618', 6, 18, '年中大促'), ('开学季', 9, 1, '学生/职场新人'),
    ('双 11', 11, 11, '全年大促'), ('双 12', 12, 12, '返场/清仓'),
    ('圣诞', 12, 25, '礼赠/聚会'),
]
SIZES = [
    {'id': 'feed-3x4', 'label': '信息流 3:4', 'w': 1080, 'h': 1440, 'safe': 72, 'headline_max': 12, 'cta_max': 8},
    {'id': 'story-9x16', 'label': '竖屏故事 9:16', 'w': 1080, 'h': 1920, 'safe': 96, 'headline_max': 10, 'cta_max': 6},
    {'id': 'banner-16x9', 'label': '横版 Banner 16:9', 'w': 1920, 'h': 1080, 'safe': 80, 'headline_max': 16, 'cta_max': 10},
    {'id': 'square-1x1', 'label': '方形社交 1:1', 'w': 1080, 'h': 1080, 'safe': 80, 'headline_max': 10, 'cta_max': 6},
]

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def parse_date(value: str) -> dt.date:
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('Date must be YYYY-MM-DD.')
    return dt.date.fromisoformat(value)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brand', required=True)
    p.add_argument('--campaign', required=True)
    p.add_argument('--date', required=True)
    p.add_argument('--year', type=int, required=True)
    p.add_argument('--tone', default='克制、温暖、有东方质感')
    p.add_argument('--product', required=True)
    p.add_argument('--palette', default='#7A2E2A,#D8B36A,#F3EBDD')
    p.add_argument('--secondary')
    p.add_argument('--secondary-date')
    p.add_argument('--headline')
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory.')
    day = parse_date(a.date)
    if day.year != a.year:
        p.error('Campaign date must fall inside --year.')
    palette = [x.strip() for x in a.palette.split(',')]
    if len(palette) < 3 or any(not re.fullmatch(r'#[0-9a-fA-F]{6}', x) for x in palette):
        p.error('Palette needs three #RRGGBB colors.')
    secondary_day = parse_date(a.secondary_date) if a.secondary_date else None
    if a.secondary and not secondary_day:
        p.error('--secondary requires --secondary-date.')
    if secondary_day and secondary_day.year != a.year:
        p.error('Secondary date must fall inside --year.')
    calendar = []
    for name, month, dd in SOLAR_TERMS:
        calendar.append({'name': name, 'date': dt.date(a.year, month, dd).isoformat(), 'type': 'solar-term',
                         'note': '参考日期，以权威节气日历为准'})
    for name, month, dd, note in COMMERCIAL:
        calendar.append({'name': name, 'date': dt.date(a.year, month, dd).isoformat(), 'type': 'commercial', 'note': note})
    calendar.append({'name': a.campaign, 'date': day.isoformat(), 'type': 'campaign', 'note': '用户确认的活动日期'})
    if secondary_day:
        calendar.append({'name': a.secondary, 'date': secondary_day.isoformat(), 'type': 'secondary-campaign', 'note': '用户确认的第二节日日期'})
    calendar.sort(key=lambda x: x['date'])
    phases = [
        {'id': 'warmup', 'label': '预热', 'start': (day - dt.timedelta(days=21)).isoformat(), 'end': (day - dt.timedelta(days=8)).isoformat(),
         'focus': '讲送礼场景与产品价值，不急着报最低价。', 'cta': '先收藏 / 预约提醒'},
        {'id': 'peak', 'label': '爆发', 'start': (day - dt.timedelta(days=7)).isoformat(), 'end': day.isoformat(),
         'focus': '讲限定组合与已确认的机制，CTA 明确。', 'cta': '立即加购 / 到店体验'},
        {'id': 'return', 'label': '返场', 'start': (day + dt.timedelta(days=1)).isoformat(), 'end': (day + dt.timedelta(days=7)).isoformat(),
         'focus': '给错过的人一个补位方案，不制造假倒计时。', 'cta': '返场选购 / 咨询顾问'},
    ]
    headline = (a.headline or f'把{a.campaign}带回家').strip()
    if len(re.sub(r'\s+', '', headline)) > 12:
        p.error('Headline must be 12 Chinese characters or fewer for the 3:4 master.')
    copy = {
        'warmup': {'headline': headline, 'subline': f'{a.product} · 提前准备一份心意', 'cta': '先收藏'},
        'peak': {'headline': headline, 'subline': f'{a.product} · {a.campaign}限定', 'cta': '立即选购'},
        'return': {'headline': '错过的，还能补上', 'subline': f'{a.product} · 返场少量', 'cta': '查看返场'},
        'secondary': {'headline': '月光落在茶席上', 'subline': f'{a.secondary or "第二节日"}茶礼 · 双罐装', 'cta': '节日预订'},
    }
    a.out.mkdir(parents=True)
    campaign = {'brand': a.brand, 'campaign': a.campaign, 'date': day.isoformat(), 'year': a.year,
                'tone': a.tone, 'product': a.product, 'palette': palette, 'headline': headline,
                'secondary': a.secondary, 'secondary_date': secondary_day.isoformat() if secondary_day else None,
                'phases': phases, 'copy': copy, 'sizes': SIZES, 'date_source': 'user-confirmed'}
    save(a.out / 'campaign.json', campaign)
    save(a.out / 'calendar.json', {'year': a.year, 'items': calendar,
          'disclaimer': '节气为参考日期；农历节日与平台大促以官方日历/招商规则为准。'})
    art = f'Brand: {a.brand}. Product: {a.product}. Campaign: {a.campaign}. Tone: {a.tone}. Palette {", ".join(palette)}. '
    base = (f'{art} Premium seasonal campaign key visual, editorial still life, tactile paper, ceramic, botanical or gift-ribbon detail, '
            f'soft directional window light, believable material texture, generous negative space for typography. '
            f'Blank packaging and blank tags only: no readable text, no letters, no numbers, no price, no logo, no watermark, no fake sales badge, no collage. ')
    backgrounds = [
        {'id': 'hero', 'kind': 'hero', 'label': f'{a.campaign}主视觉', 'ratio': '3:4',
         'output': 'campaign-hero.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} One refined gift set or product arrangement for {a.campaign}, centered slightly low, '
                    f'vertical 3:4, calm upper negative space for a large headline, warm premium atmosphere without cliché.')},
        {'id': 'secondary', 'kind': 'secondary', 'label': f'{a.secondary or "第二节点"}方形主视觉', 'ratio': '3:4',
         'output': 'secondary-visual.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} A second seasonal composition for {a.secondary or "another gifting moment"}, '
                    f'square-crop friendly central subject, vertical 3:4, distinct from the hero but same brand world, '
                    f'quiet premium materials and one accent detail.')},
    ]
    plan = {'schema_version': 1, 'campaign': campaign, 'calendar': calendar, 'phases': phases,
            'sizes': SIZES, 'backgrounds': backgrounds, 'paid_image_cap': 3,
            'notes': ['Solar-term dates are reference values.', 'Lunar festival dates must be confirmed by the user.',
                      'Prices, discounts and platform mechanics are outside this skill.']}
    save(a.out / 'plan.json', plan)
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in backgrounds) + '\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'calendar_items': len(calendar),
                      'phases': len(phases), 'sizes': len(SIZES), 'backgrounds': len(backgrounds)}, ensure_ascii=False))

if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
