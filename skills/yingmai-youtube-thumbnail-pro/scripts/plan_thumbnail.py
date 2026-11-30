#!/usr/bin/env python3
"""Compile a video promise into three CTR concepts and two no-text background jobs."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

SAFE_WORDS = {'guarantee', '保证', '100%', '绝对', '稳赚', '暴涨', '全网第一', '最便宜'}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def chars(text: str) -> int:
    return len(re.sub(r'\s+', '', text))

def score(hook: str, overlay: str, visual: str) -> dict:
    focus = 92 if chars(overlay) <= 8 else 78 if chars(overlay) <= 10 else 58
    curiosity = 90 if any(x in hook for x in ('为什么', '被低估', '别再', '原来', '却')) else 78
    specificity = 92 if re.search(r'\d', overlay) else 70
    emotion = 88 if visual in ('face', 'hands', 'contrast') else 76
    total = round(focus * .3 + curiosity * .2 + specificity * .2 + emotion * .3)
    return {'focus': focus, 'curiosity': curiosity, 'specificity': specificity, 'emotion': emotion, 'total': total}

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--title', required=True)
    p.add_argument('--channel', default='知识区')
    p.add_argument('--audience', required=True)
    p.add_argument('--promise', required=True)
    p.add_argument('--style', default='clean editorial tech, warm practical desk, dark graphite background')
    p.add_argument('--accent', default='#FFD447', help='One accent hex')
    p.add_argument('--face-ref', type=Path, help='Authorized presenter reference')
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory.')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', a.accent):
        p.error('Accent must be #RRGGBB.')
    if any(word.lower() in (a.title + a.promise).lower() for word in SAFE_WORDS):
        p.error('Title/promise contains a claim that cannot be responsibly guaranteed; rewrite before planning.')
    refs = []
    if a.face_ref:
        ref = a.face_ref.expanduser().resolve()
        if not ref.is_file() or ref.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
            p.error('Face reference must be an authorized real PNG/JPEG.')
        refs.append({'role': 'authorized-presenter', 'path': str(ref), 'sha256': digest(ref)})
    number = re.search(r'(\d+(?:\.\d+)?)\s*(?:%|个|分钟|小时)', a.title + ' ' + a.promise)
    concrete = number.group(0) if number else '一套方法'
    concepts = [
        {'id': 'v1-result', 'label': '结果反差', 'hook': 'Before / After', 'overlay': f'3 小时\n→ 30 分钟',
         'headline': a.title, 'subline': '同一份周报，换一套工作流', 'visual': 'face', 'background': 'bg-face',
         'copy_zh': '把结果压缩成一个可核对的对比，不做夸张承诺。', 'accent': a.accent,
         'ctr': score('反差', '3 小时→30 分钟', 'face')},
        {'id': 'v2-loss', 'label': '损失规避', 'hook': '你可能正在浪费', 'overlay': '别再\n手动做周报',
         'headline': a.promise, 'subline': '3 个可复用的自动化动作', 'visual': 'hands', 'background': 'bg-hands',
         'copy_zh': '先指出重复劳动，再给视频里的具体解法。', 'accent': '#FF6B4A',
         'ctr': score('别再', '别再手动做周报', 'hands')},
        {'id': 'v3-list', 'label': '具体清单', 'hook': '被低估的方法', 'overlay': '一套流程\n就够用了',
         'headline': a.title, 'subline': '不换软件，也能立刻开始', 'visual': 'object', 'background': 'bg-hands',
         'copy_zh': '用数字降低理解成本，但只在视频确实给出对应数量时使用。', 'accent': '#7ED6C4',
         'ctr': score('被低估', '一套流程 就够用了', 'object')},
    ]
    for index, concept in enumerate(concepts, 1):
        if chars(concept['overlay']) > 10:
            concept['overlay'] = concept['overlay'][:10]
        concept['number'] = f'{index:02d}'
    a.out.mkdir(parents=True)
    face_rule = ('Use the authorized presenter reference as the same real adult person. ' if refs
                 else 'Do not depict a recognizable real person; use hands, a back view or an original fictional presenter. ')
    base = (f'{a.style}. 16:9 YouTube/Bilibili knowledge thumbnail background plate. One clear focal subject, '
            f'dramatic but believable lighting, strong separation, clean negative space on the right for large typography. '
            f'Audience: {a.audience}. Channel: {a.channel}. Topic: {a.promise}. {face_rule}'
            f'No text, no letters, no numbers, no logos, no watermark, no UI, no fake income screenshots, no collage. '
            f'High micro-contrast, realistic skin and materials, one accent color {a.accent} used sparingly.')
    backgrounds = [
        {'id': 'bg-face', 'kind': 'background', 'label': '人物反应底图', 'ratio': '16:9',
         'output': 'background-face.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} Chest-up original presenter at a warm desk, expressive but natural reaction of focused surprise, '
                    f'looking slightly off camera, face on the left third, hands visible and anatomically correct, '
                    f'dark graphite studio falling into shadow on the right.')},
        {'id': 'bg-hands', 'kind': 'background', 'label': '桌面动作底图', 'ratio': '16:9',
         'output': 'background-hands.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} Close editorial view of two adult hands organizing a paper weekly report beside a laptop, '
                    f'one hand pointing at a clean abstract chart shape with no readable labels, '
                    f'warm desk lamp, deep graphite background, object-focused negative space on the right.')},
    ]
    plan = {'schema_version': 1, 'title': a.title, 'channel': a.channel, 'audience': a.audience,
            'promise': a.promise, 'accent': a.accent, 'style': a.style, 'reference_images': refs,
            'concepts': concepts, 'backgrounds': backgrounds, 'render_size': [1280, 720],
            'safe_margin': 64, 'claims': {'concrete_claim': concrete,
            'verified': bool(re.search(r'(?:\d|小时|分钟|%)', a.promise)),
            'rule': 'Keep thumbnail numbers aligned with the video and source brief; do not invent results.'}}
    save(a.out / 'plan.json', plan)
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in backgrounds) + '\n', encoding='utf-8')
    cards = '\n'.join(f"- {c['number']} {c['label']}: {c['overlay'].replace(chr(10), ' / ')} · CTR {c['ctr']['total']}" for c in concepts)
    (a.out / 'ctr-scorecard.md').write_text('# CTR concept scorecard\n\n' + cards + '\n\nScores are design heuristics, not performance predictions.\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'concepts': len(concepts),
                      'backgrounds': len(backgrounds), 'render_size': [1280, 720]}, ensure_ascii=False))

if __name__ == '__main__':
    main()
