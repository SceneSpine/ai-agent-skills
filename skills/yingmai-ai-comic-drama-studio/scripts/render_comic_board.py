#!/usr/bin/env python3
"""Render a comic-drama board with real panels, speech bubbles, HTML/SVG and PNG."""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from audit_comic import digest, dimensions


def uri(path: Path) -> str:
    data = path.read_bytes()
    mime = "image/png" if data.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--png", action="store_true")
    p.add_argument("--chrome")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = plan["jobs"]
    if len(jobs) != 3:
        p.error("The evidence board expects exactly three generated keyframes under the 3-image budget.")
    for job in jobs:
        target = a.plan.parent / job["output"]
        if job["state"] != "succeeded" or digest(target) != job.get("sha256"):
            p.error("Panel missing or changed: " + job["id"])
        dimensions(target)

    cards = []
    for index, job in enumerate(jobs, 1):
        panel = next((item for item in plan["panels"] if item["index"] == int(job["id"].split("-")[1])), None)
        if not panel:
            p.error("Panel metadata missing for " + job["id"])
        reviewed = (job.get("visual_review") or {}).get("verdict") == "pass"
        bubble_class = "lead" if index == 1 else ("cover-right" if index == 2 else "cover-center")
        cards.append(f"""
        <article class="panel">
          <div class="frame">
            <img src="{uri(a.plan.parent / job['output'])}" alt="{html.escape(job['label'])}">
            <div class="bubble {bubble_class}">
              <b>{html.escape(panel['speaker'])}</b><span>{html.escape(panel['dialogue'])}</span>
            </div>
            <div class="sfx">{html.escape(panel['sfx'])}</div>
          </div>
          <div class="caption"><span>PANEL {panel['index']:02d}</span><strong>{html.escape(panel['label'])}</strong><em>{'已复核' if reviewed else '待复核'}</em></div>
        </article>""")

    bible = "".join(
        f"<li><b>{html.escape(c['name'])}</b><span>{html.escape(' / '.join(c['traits']))}</span></li>"
        for c in plan["characters"]
    )
    beat_cards = "".join(
        f'<div class="beat"><span>PANEL {job["id"].split("-")[1]} / {html.escape(job["label"])}</span>'
        f'<p>{html.escape(job["dialogue"])}</p></div>'
        for job in jobs
    )
    template = (Path(__file__).resolve().parents[1] / "templates/comic-board.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{TITLE}}", html.escape(plan["title"]))
        .replace("{{GENRE}}", html.escape(plan["genre_label"] + " · " + plan["style_label"]))
        .replace("{{LEAD}}", html.escape(plan["lead"]))
        .replace("{{BIBLE}}", bible)
        .replace("{{BEAT_CARDS}}", beat_cards)
        .replace("{{PANELS}}", "".join(cards))
        .replace("{{STORY}}", html.escape(plan["story"][:180]))
    )
    (a.out / "comic-board.html").write_text(page, encoding="utf-8")

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
        '<rect width="1800" height="1400" fill="#efe8d8"/>',
        '<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#171512">',
        '<text x="64" y="72" font-size="16" letter-spacing="5" fill="#8c4b3e">YINGMAI / COMIC DRAMA STUDIO</text>',
        f'<text x="64" y="146" font-size="54">{html.escape(plan["title"])}</text>',
        f'<text x="64" y="186" font-size="20" fill="#776f63">{html.escape(plan["genre_label"] + " · " + plan["style_label"] + " · LEAD " + plan["lead"])}</text>',
        "</g>",
    ]
    for index, job in enumerate(jobs):
        panel = next(item for item in plan["panels"] if item["index"] == int(job["id"].split("-")[1]))
        x = 64 + index * 520
        svg.append(f'<g id="panel-{panel["index"]}">')
        svg.append(f'<image x="{x}" y="238" width="450" height="600" preserveAspectRatio="xMidYMid slice" href="{uri(a.plan.parent / job["output"])}"/>')
        svg.append(f'<rect x="{x+20}" y="268" width="300" height="92" rx="14" fill="#fffaf0" stroke="#171512" stroke-width="2"/>')
        svg.append(f'<text x="{x+38}" y="300" font-size="17" fill="#8c4b3e">{html.escape(panel["speaker"])}</text>')
        svg.append(f'<text x="{x+38}" y="332" font-size="20">{html.escape(panel["dialogue"])}</text>')
        svg.append(f'<text x="{x}" y="888" font-size="20">{html.escape(panel["label"])}</text>')
        svg.append(f'<text x="{x}" y="918" font-size="15" fill="#776f63">PANEL {panel["index"]:02d} · {html.escape(panel["sfx"])}</text>')
        svg.append("</g>")
    svg.append('<g font-family="PingFang SC,Microsoft YaHei,sans-serif">')
    svg.append('<text x="64" y="1010" font-size="14" letter-spacing="3" fill="#8c4b3e">CHARACTER BIBLE / 角色一致性锁</text>')
    for i, character in enumerate(plan["characters"][:4]):
        svg.append(f'<text x="64" y="{1052 + i * 34}" font-size="20">{html.escape(character["name"])}</text>')
        svg.append(f'<text x="230" y="{1052 + i * 34}" font-size="17" fill="#5e574c">{html.escape(" / ".join(character["traits"]))}</text>')
    svg.append('<text x="64" y="1240" font-size="14" letter-spacing="3" fill="#8c4b3e">STORY / 故事切片</text>')
    svg.append(f'<foreignObject x="64" y="1260" width="1640" height="90"><div xmlns="http://www.w3.org/1999/xhtml" style="font:17px/1.7 PingFang SC,sans-serif;color:#3f3a33">{html.escape(plan["story"][:180])}</div></foreignObject>')
    svg.append('<text x="1736" y="1350" text-anchor="end" font-size="14" fill="#776f63">3 real keyframes · speech bubbles layered by HTML/SVG · 影脉科技 Harvey AI 工坊</text>')
    svg.append("</g></svg>")
    (a.out / "comic-board.svg").write_text("\n".join(svg), encoding="utf-8")

    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready. PNG requires Chrome/Chromium; rerun with --chrome.")
        target = (a.out / "comic-board.png").resolve()
        with tempfile.TemporaryDirectory(prefix="comic-chrome-") as temp:
            command = [
                chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                "--allow-file-access-from-files", f"--user-data-dir={temp}",
                "--window-size=1800,1400", "--force-device-scale-factor=1",
                "--virtual-time-budget=7000", f"--screenshot={target}",
                (a.out / "comic-board.html").resolve().as_uri(),
            ]
            result = subprocess.run(command, capture_output=True, timeout=60)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome PNG failed; HTML + SVG retained.")
        if dimensions(target) != (1800, 1400):
            raise SystemExit("Unexpected rendered PNG dimensions")
    print(json.dumps({"out": str(a.out.resolve()), "files": [f.name for f in a.out.iterdir() if f.is_file()]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
