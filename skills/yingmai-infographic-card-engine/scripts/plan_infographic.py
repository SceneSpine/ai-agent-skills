#!/usr/bin/env python3
"""Turn sourced facts into a five-part infographic hierarchy and layout plan."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def parse_facts(raw: str) -> list[dict]:
    rows = []
    for index, item in enumerate([x.strip() for x in raw.split(';') if x.strip()], 1):
        parts = [x.strip() for x in item.split('|')]
        if len(parts) < 2:
            raise ValueError(f'Fact {index} needs claim|source at minimum.')
        claim, source = parts[0], parts[1]
        value = parts[2] if len(parts) > 2 else ''
        rows.append({'id': f'F{index:02d}', 'claim': claim, 'source': source, 'value': value,
                     'numbers': re.findall(r'\d+(?:\.\d+)?(?:\s*(?:%|mg|小时|h|分钟|倍|岁|天))?', claim + ' ' + value)})
    return rows

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brief', required=True)
    p.add_argument('--audience', required=True)
    p.add_argument('--facts', required=True, help='claim|source|value; separated by semicolons')
    p.add_argument('--source-url', action='append', default=[])
    p.add_argument('--style', choices=['editorial', 'warm', 'clinical'], default='editorial')
    p.add_argument('--accent', default='#C75B39')
    p.add_argument('--action', action='append', default=[], help='title|description|fact-id; repeat 3 times')
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory.')
    facts = parse_facts(a.facts)
    if not 3 <= len(facts) <= 8:
        p.error('Provide 3–8 sourced facts.')
    if any(len(f['claim']) > 90 for f in facts):
        p.error('A fact claim exceeds 90 characters; split it.')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', a.accent):
        p.error('Accent must be #RRGGBB.')
    tones = {
        'editorial': {'label': '编辑档案', 'ground': '#F0EBE1', 'ink': '#1D211C', 'muted': '#62685D',
                      'direction': 'editorial paper archive, warm bone paper, black ink, one rust accent, generous white space'},
        'warm': {'label': '暖调科普', 'ground': '#F4EBDD', 'ink': '#27231D', 'muted': '#75695A',
                 'direction': 'warm human explainer, oat paper, amber light, soft illustration, approachable'},
        'clinical': {'label': '冷静研究', 'ground': '#EDF0EE', 'ink': '#18201D', 'muted': '#5F6C67',
                     'direction': 'clinical research brief, cool grey-green, precise grid, restrained diagrams'},
    }
    tone = tones[a.style]
    a.out.mkdir(parents=True)
    hero = facts[0]
    mechanisms = facts[1:4]
    if a.action:
        actions = []
        for index, raw in enumerate(a.action, 1):
            parts = [x.strip() for x in raw.split('|')]
            if len(parts) != 3 or parts[2] not in {f['id'] for f in facts}:
                raise ValueError(f'Action {index} must be title|description|fact-id.')
            fact = next(f for f in facts if f['id'] == parts[2])
            actions.append({'title': parts[0], 'claim': parts[1], 'source': fact['source'], 'fact_id': fact['id']})
    else:
        actions = [{'title': f'行动 {i+1}', 'claim': f"围绕「{f['claim'][:18]}」设置一个本周可验证的小动作。", 'source': f['source'], 'fact_id': f['id']}
                   for i, f in enumerate(facts[4:] or facts[1:3])]
    sections = [
        {'id': 'hook', 'type': 'hero', 'kicker': '01 / 先看结论', 'title': a.brief,
         'body': hero['claim'] + (f"（{hero['value']}）" if hero['value'] else ''),
         'stat': hero['value'] or '—', 'fact_ids': [hero['id']], 'height': 700},
        {'id': 'context', 'type': 'context', 'kicker': '02 / 为什么会这样', 'title': '不是一个因素',
         'body': '把问题拆成可观察的变量：睡眠、摄入、时间与行为。每一条都要有来源，不用“据说”。',
         'stat': f'{len(facts)} 条证据', 'fact_ids': [f['id'] for f in facts], 'height': 240},
        {'id': 'mechanism', 'type': 'cards', 'kicker': '03 / 三个机制', 'title': '身体在同时处理三件事',
         'body': '机制卡只解释因果关系，不堆砌术语。', 'stat': '', 'fact_ids': [f['id'] for f in mechanisms],
         'items': [{'title': f'机制 {i+1}', 'claim': f['claim'], 'value': f['value'], 'source': f['source']} for i, f in enumerate(mechanisms)],
         'height': 520},
        {'id': 'actions', 'type': 'checklist', 'kicker': '04 / 今天就能做', 'title': '把建议缩到 3 件',
         'body': '行动建议必须由前面的证据支撑，不写“多喝热水”这种空话。',
         'stat': '', 'fact_ids': [f['fact_id'] for f in actions] if a.action else [f['id'] for f in actions],
         'items': actions,
         'height': 360},
        {'id': 'sources', 'type': 'sources', 'kicker': '05 / 来源与口径', 'title': '每个数字都能回到原文',
         'body': '来源按出现顺序排列；不同人群、年份和口径不可混用。',
         'stat': f'{len({f["source"] for f in facts})} 个来源', 'fact_ids': [f['id'] for f in facts], 'height': 460},
    ]
    total_height = 340 + sum(s['height'] for s in sections) + 200
    ledger = {'topic': a.brief, 'audience': a.audience, 'facts': facts,
              'source_urls': a.source_url, 'rules': ['Do not invent numbers.', 'Do not turn correlation into causation.',
              'Keep population and year with the claim.', 'Show limitations next to the source list.']}
    save(a.out / 'data-source.json', ledger)
    layout = {'schema_version': 1, 'brief': a.brief, 'audience': a.audience, 'style': a.style, 'tone': tone,
              'accent': a.accent, 'width_px': 1200, 'height_px': total_height, 'sections': sections,
              'mechanism_facts': [f['id'] for f in mechanisms],
              'action_facts': [f.get('fact_id', f.get('id')) for f in actions],
              'assumptions': ['Layout is generated from supplied facts only.', 'Height is a layout target, not a claim about reading time.']}
    save(a.out / 'layout.json', layout)
    art = (f'{tone["direction"]}, accent {a.accent}. Topic: {a.brief}. Audience: {a.audience}. '
           f'No text, no letters, no numbers, no graphs with labels, no logo, no watermark. ')
    backgrounds = [
        {'id': 'hero-illustration', 'kind': 'illustration', 'label': '主视觉编辑插画', 'ratio': '3:4',
         'output': 'hero-illustration.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{art} A single editorial conceptual still life that communicates an afternoon energy dip without literal medical imagery: '
                    f'a desk clock, a half-finished coffee, soft paper cards and a shaft of late-afternoon light, '
                    f'sculptural composition, tactile paper and ceramic, vertical 3:4, calm and intelligent.')},
        {'id': 'mechanism-illustration', 'kind': 'illustration', 'label': '机制隐喻插画', 'ratio': '3:4',
         'output': 'mechanism-illustration.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{art} A single abstract editorial illustration of three overlapping rhythms or waves made from cut paper, '
                    f'suggesting sleep, caffeine and circadian timing without axes or labels, warm bone paper and rust accent, '
                    f'vertical 3:4, museum-poster restraint.')},
    ]
    plan = {'schema_version': 1, 'layout': layout, 'ledger': ledger, 'backgrounds': backgrounds,
            'paid_image_cap': 3, 'long_image_is_rendered_not_generated': True}
    save(a.out / 'plan.json', plan)
    notes = ['# Source notes', '', f"Topic: {a.brief}", '']
    for f in facts:
        notes.append(f"- **{f['id']}** {f['claim']} — {f['source']}" + (f" (value: {f['value']})" if f['value'] else ''))
    notes += ['', '## URLs', ''] + [f'- {u}' for u in a.source_url]
    notes += ['', '核对口径、年份与人群后再发布；本文件不是独立事实核查报告。', '']
    (a.out / 'source-notes.md').write_text('\n'.join(notes), encoding='utf-8')
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in backgrounds) + '\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'facts': len(facts),
                      'sections': len(sections), 'height_px': total_height, 'illustrations': 2}, ensure_ascii=False))

if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
