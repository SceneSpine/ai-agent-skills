#!/usr/bin/env python3
"""Compile event facts and a style brief into a validated invitation plan and ICS file."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, re, shutil
from pathlib import Path

STYLES = {
    'garden': {
        'label': '森系花园', 'palette': ['#39483a', '#c9b89a', '#f3eee4', '#8a5a44'],
        'display': '"Songti SC","Noto Serif SC",Georgia,serif', 'body': '"PingFang SC","Noto Sans SC",sans-serif',
        'direction': 'quiet garden editorial, moss green and cream, soft mist, heirloom paper, restrained botanical shadow',
        'ornament': 'single-line botanical rule',
    },
    'editorial': {
        'label': '现代编辑', 'palette': ['#15171a', '#f4f1eb', '#a9a293', '#b54b35'],
        'display': '"Bodoni 72","Times New Roman","Songti SC",serif', 'body': '"PingFang SC","Helvetica Neue",sans-serif',
        'direction': 'international editorial art direction, precise grid, high-contrast serif, bone white paper, one rust accent, architectural shadow',
        'ornament': 'hairline grid and wide tracking',
    },
    'chinese': {
        'label': '新中式', 'palette': ['#25221e', '#f0e8d8', '#9e3f32', '#b9a684'],
        'display': '"Songti SC","STSong",serif', 'body': '"Kaiti SC","STKaiti","Songti SC",serif',
        'direction': 'contemporary Chinese wedding invitation, rice-paper ivory, ink black, seal red accent, restrained negative space, no invented traditional motifs',
        'ornament': 'seal square and vertical rule',
    },
    'salon': {
        'label': '沙龙极简', 'palette': ['#2d3033', '#e8e1d8', '#a68f7b', '#6d7d74'],
        'display': '"Songti SC","Noto Serif SC",serif', 'body': '"PingFang SC","Noto Sans SC",sans-serif',
        'direction': 'intimate creative salon, soft Morandi palette, linen texture, low warm light, quiet confidence, no luxury cliché',
        'ornament': 'numbered agenda and generous white space',
    },
}
EVENT_DEFAULTS = {
    'wedding': ('婚礼', '诚邀您见证我们的婚礼'),
    'launch': ('发布会', '诚邀您莅临新品发布'),
    'salon': ('沙龙', '诚邀您参加一场小型分享'),
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def parse_date(value: str) -> dt.date:
    normalized = value.strip().replace('年', '-').replace('月', '-').replace('日', '')
    normalized = normalized.replace('/', '-').replace('.', '-')
    m = re.match(r'^(\d{4})-(\d{1,2})-(\d{1,2})$', normalized)
    if not m:
        raise ValueError('Date must be YYYY-MM-DD or 2027年5月20日.')
    return dt.date(*map(int, m.groups()))

def ics_escape(value: str) -> str:
    return value.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

def fold(line: str) -> str:
    out, current = [], line
    while len(current.encode('utf-8')) > 73:
        cut = 73
        while len(current[:cut].encode('utf-8')) > 73:
            cut -= 1
        out.append(current[:cut])
        current = ' ' + current[cut:]
    out.append(current)
    return '\r\n'.join(out)

def build_ics(event: dict) -> str:
    start = dt.datetime.fromisoformat(event['start_iso'])
    end = dt.datetime.fromisoformat(event['end_iso'])
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Yingmai//Event Invitation//CN',
             'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'BEGIN:VEVENT',
             f'UID:{event["slug"]}-{event["start_iso"]}@yingmai', f'DTSTAMP:{stamp}',
             f'DTSTART;TZID=Asia/Shanghai:{start.strftime("%Y%m%dT%H%M%S")}',
             f'DTEND;TZID=Asia/Shanghai:{end.strftime("%Y%m%dT%H%M%S")}',
             f'SUMMARY:{ics_escape(event["title"])}',
             f'LOCATION:{ics_escape(event["venue"] + " " + event["address"])}',
             f'DESCRIPTION:{ics_escape(event["invitation_line"] + " RSVP by " + event["rsvp_by"])}',
             'END:VEVENT', 'END:VCALENDAR']
    return '\r\n'.join(fold(x) for x in lines) + '\r\n'

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--brief', required=True)
    p.add_argument('--type', choices=list(EVENT_DEFAULTS), default='wedding')
    p.add_argument('--names', required=True, help='Hosts, couple or brand names')
    p.add_argument('--title')
    p.add_argument('--date', required=True, help='YYYY-MM-DD or 2027年5月20日')
    p.add_argument('--time', default='16:00')
    p.add_argument('--duration', type=int, default=180, help='Minutes')
    p.add_argument('--city', required=True)
    p.add_argument('--venue', required=True)
    p.add_argument('--address', default='详细地址待确认')
    p.add_argument('--guests', type=int, default=60)
    p.add_argument('--rsvp-by', help='YYYY-MM-DD; defaults to 7 days before for wedding/salon, 3 days for launch')
    p.add_argument('--rsvp-url', default='')
    p.add_argument('--contact', default='')
    p.add_argument('--style', choices=list(STYLES), default='editorial')
    p.add_argument('--palette', help='Comma-separated hexes; defaults to the style palette')
    p.add_argument('--existing-image', type=Path, help='Existing real stationery image, registered without paying again')
    p.add_argument('--existing-receipt', default='pre-existing-real-output')
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error('Output directory exists; choose a new run directory.')
    day = parse_date(a.date)
    if a.guests < 1 or a.guests > 5000:
        p.error('Guests must be between 1 and 5000.')
    try:
        start_time = dt.time.fromisoformat(a.time)
    except ValueError:
        p.error('Time must be HH:MM, 24-hour.')
    start = dt.datetime.combine(day, start_time)
    end = start + dt.timedelta(minutes=a.duration)
    default_rsvp = day - dt.timedelta(days=3 if a.type == 'launch' else 7)
    rsvp = parse_date(a.rsvp_by) if a.rsvp_by else default_rsvp
    if rsvp >= day:
        p.error('RSVP deadline must be before the event date.')
    style = STYLES[a.style]
    palette = [x.strip() for x in a.palette.split(',')] if a.palette else style['palette']
    if len(palette) < 3 or any(not re.fullmatch(r'#[0-9a-fA-F]{6}', x) for x in palette):
        p.error('Palette needs at least 3 #RRGGBB values.')
    kind_label, default_line = EVENT_DEFAULTS[a.type]
    title = (a.title or '').strip() or (f'{a.names} · {kind_label}')
    slug = re.sub(r'[^a-z0-9]+', '-', f'{a.type}-{day.isoformat()}-{a.names.lower()}')[:60].strip('-')
    missing = []
    if '待确认' in a.address or len(a.address.strip()) < 6:
        missing.append('detailed_address')
    if not a.rsvp_url:
        missing.append('rsvp_url')
    if not a.contact:
        missing.append('contact')
    event = {'slug': slug or 'event', 'type': a.type, 'type_label': kind_label, 'title': title,
             'names': a.names, 'date': day.isoformat(), 'weekday': '星期' + '一二三四五六日'[day.weekday()],
             'start': start.strftime('%H:%M'), 'end': end.strftime('%H:%M'),
             'start_iso': start.isoformat(), 'end_iso': end.isoformat(), 'city': a.city,
             'venue': a.venue, 'address': a.address, 'guests': a.guests,
             'rsvp_by': rsvp.isoformat(), 'rsvp_url': a.rsvp_url, 'contact': a.contact,
             'style': a.style, 'style_label': style['label'], 'palette': palette,
             'font_display': style['display'], 'font_body': style['body'],
             'invitation_line': default_line, 'brief': a.brief, 'missing': missing,
             'agenda': default_agenda(a.type, start)}
    a.out.mkdir(parents=True)
    save(a.out / 'event.json', event)
    art = f'{style["direction"]}. Palette anchored in {", ".join(palette)}. Atmosphere for a {kind_label}: {a.brief}.'
    jobs = [
        {'id': 'stationery', 'kind': 'stationery', 'label': '请柬纸品氛围', 'ratio': '3:4',
         'output': 'stationery-stilllife.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'Photorealistic editorial still life for an event invitation. {art} '
                    f'Show tactile invitation cards, envelopes and a restrained botanical or material detail on a fine-textured surface. '
                    f'Important: ALL paper is blank or uses abstract debossed marks; absolutely no readable text, no letters, no fake calligraphy, no logo, no watermark. '
                    f'Soft directional daylight, realistic paper fibres, shallow depth of field, vertical composition with generous margins.')},
        {'id': 'venue', 'kind': 'venue', 'label': '场地与花艺氛围', 'ratio': '4:3',
         'output': 'venue-atmosphere.png', 'state': 'planned', 'visual_review': None,
         'prompt': (f'Photorealistic architectural and floral atmosphere for a {kind_label} at a venue in {a.city}. {art} '
                    f'No people, no readable signage, no text, no logo, no watermark. Shot like a quiet editorial venue portrait: '
                    f'tablescape or ceremony detail, natural material texture, believable daylight, refined negative space for later typography overlay.')},
    ]
    if a.existing_image:
        source = a.existing_image.expanduser().resolve()
        if not source.is_file() or source.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
            p.error('Existing image must be a real PNG/JPEG.')
        target = a.out / jobs[0]['output']
        shutil.copyfile(source, target)
        jobs[0].update(state='succeeded', provider='pre-existing-paid-asset', external_receipt=a.existing_receipt,
                       sha256=digest(target), visual_review=None)
    plan = {'schema_version': 1, 'event': event, 'style_rules': style, 'jobs': jobs,
            'paid_image_cap': 3, 'assumptions': ['Generated imagery is atmosphere, not documentary photography of the real venue.',
                                                  'RSVP, address and contact must be confirmed by the host before publishing.']}
    save(a.out / 'plan.json', plan)
    (a.out / 'invitation.ics').write_text(build_ics(event), encoding='utf-8')
    (a.out / 'prompts.md').write_text('\n\n'.join(f"## {j['id']}\n\n{j['prompt']}" for j in jobs) + '\n', encoding='utf-8')
    print(json.dumps({'plan': str((a.out / 'plan.json').resolve()), 'event': event['title'],
                      'missing': missing, 'jobs': len(jobs)}, ensure_ascii=False))

def default_agenda(kind: str, start: dt.datetime) -> list[dict]:
    if kind == 'wedding':
        rows = [('宾客入场', 0), ('仪式开始', 30), ('合影与茶歇', 60), ('晚宴', 90), ('自由交流', 150)]
    elif kind == 'launch':
        rows = [('签到与预览', 0), ('主题分享', 20), ('产品揭幕', 45), ('体验与交流', 65), ('自由采访', 100)]
    else:
        rows = [('签到与咖啡', 0), ('开场与自我介绍', 15), ('主题分享', 30), ('圆桌讨论', 60), ('自由连接', 90)]
    return [{'time': (start + dt.timedelta(minutes=m)).strftime('%H:%M'), 'label': label} for label, m in rows]

if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
