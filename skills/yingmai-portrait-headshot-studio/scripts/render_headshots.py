#!/usr/bin/env python3
"""Render a professional headshot contact sheet, editable SVG and optional PNG."""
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
            raise SystemExit("Incomplete headshot: " + job["id"])
    cards = "".join(
        f'<figure><img alt="{html.escape(j["label"])}" src="{uri(a.plan.parent/j["output"])}">'
        f'<figcaption><span>{html.escape(j["label"])}</span><small>{"已看脸复核" if (j.get("visual_review") or {}).get("verdict")=="pass" else "待身份复核"}</small></figcaption></figure>'
        for j in plan["jobs"][:3]
    )
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
           '<rect width="1800" height="1400" fill="#15171a"/>',
           '<g id="typography" font-family="PingFang SC,Arial" fill="#f1eee7">',
           '<text x="62" y="72" font-size="16" letter-spacing="4" fill="#b9a47b">YINGMAI / PORTRAIT STUDIO</text>',
           '<text x="62" y="158" font-size="58" font-family="Songti SC,Georgia">同一个人，三种专业表达。</text>',
           '<text x="62" y="202" font-size="19" fill="#aaa59b">身份锁定 · 自然皮肤 · 商业影棚与编辑光</text></g>']
    for i, job in enumerate(plan["jobs"][:3]):
        x = 62 + i * 564
        svg.append(f'<g id="look-{i+1}"><image x="{x}" y="258" width="530" height="706" preserveAspectRatio="xMidYMid slice" href="{uri(a.plan.parent/job["output"])}"/>'
                   f'<text x="{x}" y="1000" font-size="22" font-family="Arial" fill="#f1eee7">{html.escape(job["label"])}</text></g>')
    svg.append('<g id="rules" font-family="Arial" font-size="17" fill="#8f8b84">'
               '<text x="62" y="1090">IDENTITY LOCK / FACE ANATOMY / NATURAL PORES / NO BEAUTY RESHAPING</text>'
               '<text x="62" y="1124">Adult authorization recorded · AI retouch, not identity verification</text></g>')
    svg.append('<text x="62" y="1330" font-family="Arial" font-size="15" fill="#77736c">影脉科技 Harvey AI 工坊 · portrait concept for professional use</text></svg>')
    template = (Path(__file__).resolve().parents[1] / "templates/headshot-sheet.html").read_text(encoding="utf-8")
    page = (template.replace("{{CARDS}}", cards)
            .replace("{{BRIEF}}", html.escape(plan["brief"]))
            .replace("{{CONSENT}}", html.escape(plan["consent"]["basis"])))
    (a.out / "headshot-sheet.html").write_text(page, encoding="utf-8")
    (a.out / "headshot-sheet.svg").write_text("\n".join(svg), encoding="utf-8")
    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready; PNG needs Chrome/Chromium.")
        target = (a.out / "headshot-sheet.png").resolve()
        with tempfile.TemporaryDirectory(prefix="portrait-chrome-") as temp:
            command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                       "--allow-file-access-from-files", f"--user-data-dir={temp}", "--window-size=1800,1400",
                       "--force-device-scale-factor=1", "--virtual-time-budget=5000", f"--screenshot={target}",
                       (a.out / "headshot-sheet.html").resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=70)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome render failed; HTML + SVG retained.")
        if dims(target) != (1800, 1400):
            raise SystemExit("Unexpected PNG dimensions")
    print(json.dumps({"out": str(a.out.resolve()), "files": [f.name for f in a.out.iterdir() if f.is_file()],
                      "consent": plan["consent"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
