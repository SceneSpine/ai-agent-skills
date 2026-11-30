#!/usr/bin/env python3
"""Render a 15-second storyboard with keyframes, captions and no fake video."""
from __future__ import annotations
import argparse, base64, html, json, shutil, subprocess, tempfile
from pathlib import Path

def uri(path: Path) -> str:
    b = path.read_bytes()
    mime = "image/png" if b.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(b).decode()

def dims(path: Path) -> tuple[int, int]:
    import struct
    b = path.read_bytes()
    if b.startswith(b"\x89PNG"):
        return struct.unpack(">II", b[16:24])
    i = 2
    while i + 9 < len(b):
        if b[i] != 255:
            i += 1
            continue
        marker = b[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    raise SystemExit("Corrupt image")

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--png", action="store_true")
    p.add_argument("--chrome")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    for job in plan["jobs"]:
        dims(a.plan.parent / job["output"])
        if job["state"] != "succeeded":
            raise SystemExit("Incomplete keyframe: " + job["id"])
    cards = "".join(
        f"""<section><div class="time">{s['start']}–{s['end']}s</div>
<img alt="{html.escape(s['label'])}" src="{uri(a.plan.parent/next(j['output'] for j in plan['jobs'] if j['shot']==s['id']))}">
<div class="cap">“{html.escape(s['caption'])}”</div>
<h3>{html.escape(s['label'])}</h3><p>{html.escape(s['visual'])}</p>
<small>{html.escape(s['transition'])}</small></section>"""
        for s in plan["shots"]
    )
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
           '<rect width="1800" height="1400" fill="#101315"/>',
           '<g id="typography" font-family="PingFang SC,Arial" fill="#f6f1e6">',
           '<text x="56" y="66" font-size="15" letter-spacing="4" fill="#d2b26e">YINGMAI / PRODUCT AD STORYBOARD</text>',
           f'<text x="56" y="145" font-size="55" font-family="Songti SC,Georgia">{html.escape(plan["product"])} · 15 秒三镜脚本</text>',
           '<text x="56" y="190" font-size="18" fill="#aaa59a">3 张真实关键帧 · 口播 · 字幕 · 异步视频交接 · 未生成 MP4</text></g>']
    for i, s in enumerate(plan["shots"]):
        x = 56 + i * 574
        job = next(j for j in plan["jobs"] if j["shot"] == s["id"])
        svg.append(f'<g id="shot-{i+1}"><image x="{x}" y="252" width="300" height="533" href="{uri(a.plan.parent/job["output"])}"/>'
                   f'<text x="{x+322}" y="278" font-size="15" fill="#d2b26e" font-family="Arial">{s["start"]}–{s["end"]}s</text>'
                   f'<rect x="{x}" y="804" width="538" height="2" fill="#3a3a34"/>'
                   f'<text x="{x}" y="852" font-size="22" font-family="Arial" fill="#f6f1e6">{html.escape(s["label"])}</text>'
                   f'<text x="{x}" y="890" font-size="17" font-family="Arial" fill="#aaa59a">{html.escape(s["caption"][:24])}</text></g>')
    svg.append('<g id="timeline"><line x1="56" y1="1040" x2="1744" y2="1040" stroke="#4a4a42"/>'
               '<line x1="56" y1="1040" x2="794" y2="1040" stroke="#d2b26e" stroke-width="5"/>'
               '<line x1="794" y1="1040" x2="1350" y2="1040" stroke="#8fa893" stroke-width="5"/>'
               '<line x1="1350" y1="1040" x2="1744" y2="1040" stroke="#c68d63" stroke-width="5"/>'
               '<text x="56" y="1085" font-size="15" fill="#aaa59a" font-family="Arial">0s HOOK</text>'
               '<text x="794" y="1085" font-size="15" fill="#aaa59a" font-family="Arial">3s PROOF</text>'
               '<text x="1350" y="1085" font-size="15" fill="#aaa59a" font-family="Arial">9s CTA</text></g>')
    svg.append('<text x="56" y="1314" font-family="Arial" font-size="15" fill="#77736c">STORYBOARD ONLY · video job not submitted, no MP4 generated · 影脉科技 Harvey AI 工坊</text></svg>')
    template = (Path(__file__).resolve().parents[1] / "templates/storyboard.html").read_text(encoding="utf-8")
    page = (template.replace("{{PRODUCT}}", html.escape(plan["product"]))
            .replace("{{BRIEF}}", html.escape(plan["brief"]))
            .replace("{{SHOTS}}", cards)
            .replace("{{VOICE}}", html.escape(plan["audio"]["tts_script"]))
            .replace("{{STATUS}}", "STORYBOARD ONLY · 未提交视频任务 · 未生成 MP4"))
    (a.out / "storyboard.html").write_text(page, encoding="utf-8")
    (a.out / "storyboard.svg").write_text("\n".join(svg), encoding="utf-8")
    (a.out / "captions.srt").write_text((a.plan.parent / "captions.srt").read_text(encoding="utf-8"), encoding="utf-8")
    (a.out / "captions.vtt").write_text((a.plan.parent / "captions.vtt").read_text(encoding="utf-8"), encoding="utf-8")
    (a.out / "voiceover.md").write_text((a.plan.parent / "voiceover.md").read_text(encoding="utf-8"), encoding="utf-8")
    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready; PNG needs Chrome/Chromium.")
        target = (a.out / "storyboard.png").resolve()
        with tempfile.TemporaryDirectory(prefix="ad-chrome-") as temp:
            command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                       "--allow-file-access-from-files", f"--user-data-dir={temp}", "--window-size=1800,1400",
                       "--force-device-scale-factor=1", "--virtual-time-budget=5000", f"--screenshot={target}",
                       (a.out / "storyboard.html").resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=70)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome render failed; HTML + SVG retained.")
        if dims(target) != (1800, 1400):
            raise SystemExit("Unexpected PNG dimensions")
    print(json.dumps({"out": str(a.out.resolve()), "files": [f.name for f in a.out.iterdir() if f.is_file()],
                      "video_generated": False}, ensure_ascii=False))

if __name__ == "__main__":
    main()
