#!/usr/bin/env python3
"""Render a self-contained HTML/SVG director board and optional 1800x1400 PNG."""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from audit_short_video import digest, dimensions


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
    if not 3 <= len(jobs) <= 4:
        p.error("The director board supports 3–4 keyframes; split larger suites into separate boards.")
    for job in jobs:
        target = a.plan.parent / job["output"]
        if job["state"] != "succeeded" or digest(target) != job.get("sha256"):
            p.error("Output missing or changed: " + job["id"])
        dimensions(target)
    if plan.get("reference_images"):
        dimensions(Path(plan["reference_images"][0]["path"]))

    panels = []
    for index, job in enumerate(jobs, 1):
        beat = next((b for b in plan["beats"] if b["beat"] == job["beat"]), plan["beats"][0])
        reviewed = (job.get("visual_review") or {}).get("verdict") == "pass"
        panels.append(f"""
        <article class="shot">
          <div class="phone"><img src="{uri(a.plan.parent / job['output'])}" alt="{html.escape(job['label'])}"></div>
          <div class="shotmeta">
            <span class="num">0{index}</span>
            <div><strong>{html.escape(job['label'])}</strong><small>{beat['start']}–{beat['end']}s · {html.escape(beat['framing'])}</small></div>
            <span class="state">{'已复核' if reviewed else '待复核'}</span>
          </div>
          <p>{html.escape(beat['subtitle'])}</p>
        </article>""")

    timeline = "".join(
        f"<div style=\"flex:{b['seconds']}\"><span>{b['start']}s</span><b>{html.escape(b['beat'])}</b></div>"
        for b in plan["beats"]
    )
    template = (Path(__file__).resolve().parents[1] / "templates/storyboard.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{TITLE}}", html.escape(plan["topic"]))
        .replace("{{META}}", f"{plan['duration']} 秒 · {plan['platform_label']} · {plan['ratio']} · {html.escape(plan['style'])}")
        .replace("{{HOOK}}", html.escape(plan["hooks"][0]["line"]))
        .replace("{{BRIEF}}", html.escape(plan["brief"]))
        .replace("{{PANELS}}", "".join(panels))
        .replace("{{TIMELINE}}", timeline)
        .replace("{{SAFE}}", html.escape(plan["safe_zone"]))
        .replace("{{CTA}}", html.escape(plan["offer"]))
    )
    (a.out / "storyboard.html").write_text(page, encoding="utf-8")

    width, height = 1800, 1400
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="1800" height="1400" fill="#111310"/>',
        '<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#ece9df">',
        '<text x="72" y="78" font-size="18" letter-spacing="4" fill="#9c9c8e">YINGMAI / SHORT VIDEO DIRECTOR</text>',
        f'<text x="72" y="154" font-size="56">{html.escape(plan["topic"])}</text>',
        f'<text x="72" y="196" font-size="22" fill="#a7a79a">{html.escape(str(plan["duration"]) + " 秒 · " + plan["platform_label"] + " · " + plan["ratio"])}</text>',
        f'<text x="72" y="276" font-size="30" fill="#d8c9a6">“{html.escape(plan["hooks"][0]["line"])}”</text>',
        "</g>",
    ]
    for index, job in enumerate(jobs):
        x = 72 + index * 570
        svg.append(f'<g id="shot-{index+1}">')
        svg.append(f'<image x="{x}" y="342" width="420" height="746" preserveAspectRatio="xMidYMid slice" href="{uri(a.plan.parent / job["output"])}"/>')
        svg.append(f'<rect x="{x}" y="342" width="420" height="746" fill="none" stroke="#3a3d35"/>')
        svg.append(f'<text x="{x}" y="1130" font-size="24">{html.escape(job["label"])}</text>')
        svg.append(f'<text x="{x}" y="1166" font-size="18" fill="#9c9c8e">0{index+1} / {html.escape(job["beat"])}</text>')
        svg.append("</g>")
    svg.append('<g font-family="PingFang SC,Microsoft YaHei,sans-serif">')
    svg.append('<text x="72" y="1280" font-size="18" fill="#9c9c8e">安全区 / SAFE ZONE</text>')
    svg.append(f'<text x="250" y="1280" font-size="18" fill="#d8d3c7">{html.escape(plan["safe_zone"])}</text>')
    svg.append('<text x="72" y="1332" font-size="18" fill="#9c9c8e">CTA</text>')
    svg.append(f'<text x="250" y="1332" font-size="18" fill="#d8d3c7">{html.escape(plan["offer"])}</text>')
    svg.append('<text x="1728" y="1332" text-anchor="end" font-size="16" fill="#77796e">AI keyframes · SceneSpine · 影脉科技 Harvey AI 工坊</text>')
    svg.append("</g></svg>")
    (a.out / "storyboard.svg").write_text("\n".join(svg), encoding="utf-8")

    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready. PNG requires Chrome/Chromium; rerun with --chrome.")
        target = (a.out / "storyboard.png").resolve()
        with tempfile.TemporaryDirectory(prefix="sv-chrome-") as temp:
            command = [
                chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                "--allow-file-access-from-files", f"--user-data-dir={temp}",
                "--window-size=1800,1400", "--force-device-scale-factor=1",
                "--virtual-time-budget=7000", f"--screenshot={target}",
                (a.out / "storyboard.html").resolve().as_uri(),
            ]
            result = subprocess.run(command, capture_output=True, timeout=60)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome PNG failed; HTML + SVG retained.")
        if dimensions(target) != (1800, 1400):
            raise SystemExit("Unexpected rendered PNG dimensions")
    print(json.dumps({
        "out": str(a.out.resolve()),
        "files": [f.name for f in a.out.iterdir() if f.is_file()],
        "editable_layers": "Typography/layout in SVG; photography remains an embedded raster.",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
