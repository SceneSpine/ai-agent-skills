#!/usr/bin/env python3
"""Build a timed three-act 12-shot Vlog storyboard from a city and route brief."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

SHOT_TEMPLATE = [
    ('S01', 'act1', 'establish', '城市建立', '广角航拍或高点全景', '24mm', '缓慢推进', '0.08', '建立地点与时间', '天空环境声 → 低频铺底'),
    ('S02', 'act1', 'establish', '街道进入', '中景跟拍背影/脚步', '35mm', '手持前行', '0.07', '把观众带入街道', '脚步声、街声'),
    ('S03', 'act1', 'detail', '第一杯咖啡', '手部特写', '50mm', '轻微推近', '0.08', '建立慢节奏质感', '磨豆、注水声'),
    ('S04', 'act1', 'detail', '食物细节', '俯拍/45° 微距', '90mm', '静止/微移', '0.07', '给出可感知的味道', '切菜、油声'),
    ('S05', 'act2', 'action', '街区行走', '侧后方中景', '35mm', '横移跟随', '0.09', '推进路线', '环境声渐强'),
    ('S06', 'act2', 'action', '人物互动', '双人中景', '50mm', '轻手持', '0.09', '加入人物关系', '自然对话片段'),
    ('S07', 'act2', 'detail', '在地细节', '招牌/器物/纹理特写', '85mm', '慢速横移', '0.07', '补充地方质感', '环境声留白'),
    ('S08', 'act2', 'transition', '离开城市', '车窗外/道路大景', '35mm', '向后拉', '0.08', '空间转场', '音乐进入新段落'),
    ('S09', 'act3', 'establish', '抵达自然', '山谷/营地全景', '24mm', '缓慢上升', '0.08', '转换情绪', '风声、鸟声'),
    ('S10', 'act3', 'action', '搭帐篷/手冲', '手部与动作中景', '50mm', '固定/轻跟随', '0.10', '展示真实过程', '拉链、火声、水声'),
    ('S11', 'act3', 'detail', '篝火/夜色', '微距火光或人物剪影', '85mm', '静止', '0.08', '情绪高点', '火噼啪声、低频'),
    ('S12', 'act3', 'closing', '收束', '人物面向镜头/远景', '35mm', '缓慢拉远', '0.11', '回到故事主张', '音乐收束、环境声'),
]
TRANSITIONS = {'cut', 'match-cut', 'whip-pan', 'speed-ramp', 'fade', 'sound-bridge', 'hard-cut'}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brief', required=True)
    p.add_argument('--city', required=True)
    p.add_argument('--days', type=int, default=2)
    p.add_argument('--duration', type=int, default=180, help='Target seconds')
    p.add_argument('--vibe', default='cinematic slow travel, warm film grain, natural sound')
    p.add_argument('--locations', required=True, help='Comma-separated route stops in intended order')
    p.add_argument('--sunset', default='18:30')
    p.add_argument('--presenter', action='store_true')
    p.add_argument('--no-drone', action='store_true')
    p.add_argument('--ref', type=Path, help='Authorized venue/presenter reference')
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory.')
    if not 60 <= a.duration <= 900:
        p.error('Duration must be 60–900 seconds.')
    locations = [x.strip() for x in a.locations.split(',') if x.strip()]
    if len(locations) < 2:
        p.error('Provide at least two route locations.')
    if len(locations) > 6:
        p.error('Keep the route to six stops or fewer; split multi-day trips.')
    refs = []
    if a.ref:
        ref = a.ref.expanduser().resolve()
        if not ref.is_file() or ref.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
            p.error('Reference must be a real PNG/JPEG.')
        refs.append({'role': 'authorized-reference', 'path': str(ref), 'sha256': digest(ref)})
    shots = []
    cursor = 0
    weights = [float(x[7]) for x in SHOT_TEMPLATE]
    total_weight = sum(weights)
    for index, (sid, act, role, title, framing, lens, movement, weight, purpose, sound) in enumerate(SHOT_TEMPLATE):
        duration = max(3, round(a.duration * float(weight) / total_weight))
        if index == 11:
            duration = a.duration - cursor
        start = cursor
        cursor += duration
        location = locations[min(len(locations) - 1, int(index / 12 * len(locations)))]
        shot = {'id': sid, 'act': act, 'role': role, 'title': title, 'location': location,
                'framing': framing, 'lens': lens, 'movement': movement,
                'duration_s': duration, 'start_s': start, 'purpose': purpose,
                'sound': sound, 'transition_out': ['match-cut', 'cut', 'sound-bridge', 'speed-ramp'][index % 4] if index < 11 else 'fade',
                'mood_frame': 'city-still' if index in (0, 1) else ('camp-still' if index in (8, 10, 11) else None)}
        shots.append(shot)
    if len(shots) != 12:
        raise ValueError('Internal shot template must contain 12 shots.')
    if a.no_drone:
        for shot in shots:
            if '航拍' in shot['framing']:
                shot['framing'] = shot['framing'].replace('航拍或', '').replace('航拍', '高点')
                shot['movement'] = '缓慢推进' if shot['id'] == 'S01' else shot['movement']
    city_ref = (f'{a.city} city texture, local architecture and street details, no famous-landmark postcard cliché. '
                f'Route: {", ".join(locations)}. ')
    presenter = ('One original adult traveler may appear small in frame, back or silhouette only, no recognizable real person. '
                 if a.presenter else 'No people in frame, or only distant anonymous silhouettes. ')
    base = (f'Photorealistic cinematic travel film still, 16:9, shot on 35mm film, {a.vibe}. '
            f'{city_ref}{presenter}Natural light, believable color grade, fine grain, no text, no letters, no signage, no logo, no watermark, no collage. ')
    backgrounds = [
        {'id': 'city-still', 'kind': 'mood', 'label': '城市建立镜头', 'ratio': '16:9',
         'output': 'city-mood-still.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} Early morning city establishing frame: quiet old street with warm side light, '
                    f'layered foreground and a distant hint of the route, wide 24mm perspective, gentle atmospheric haze, '
                    f'negative space in the sky for typography.')},
        {'id': 'camp-still', 'kind': 'mood', 'label': '营地夜景镜头', 'ratio': '16:9',
         'output': 'camp-mood-still.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'{base} Blue-hour camping frame: small tent and a controlled campfire under trees, '
                    f'warm firelight against cool dusk, soft smoke, distant mountain silhouette, 35mm cinematic framing, '
                    f'tactile ground detail, no oversized flames and no unsafe fire.')},
    ]
    plan = {'schema_version': 1, 'brief': a.brief, 'city': a.city, 'days': a.days,
            'target_duration_s': a.duration, 'vibe': a.vibe, 'locations': locations,
            'sunset': a.sunset, 'presenter': a.presenter, 'drone': not a.no_drone,
            'reference_images': refs, 'shots': shots, 'backgrounds': backgrounds,
            'acts': {'act1': '建立地点与人物', 'act2': '进入街区与在地细节', 'act3': '自然/夜晚与情绪收束'},
            'production_notes': ['Confirm opening hours, weather, sunset and drone permission before shooting.',
                                 'Route map is conceptual ordering, not a navigation estimate.',
                                 'Mood stills are visual references, not documentary frames of the real trip.']}
    a.out.mkdir(parents=True)
    save(a.out / 'plan.json', plan)
    save(a.out / 'shotlist.json', {'city': a.city, 'target_duration_s': a.duration, 'shots': shots})
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in backgrounds) + '\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'shots': len(shots),
                      'duration_s': cursor, 'locations': locations, 'mood_frames': len(backgrounds)}, ensure_ascii=False))

if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
