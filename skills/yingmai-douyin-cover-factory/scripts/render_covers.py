#!/usr/bin/env python3
"""Render three exact-size covers and a 1800x1400 comparison board."""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from audit_covers import digest, dimensions


def uri(path: Path) -> str:
    data = path.read_bytes()
    mime = "image/png" if data.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def chrome_path(explicit: str | None) -> str | None:
    chrome = explicit or shutil.which("google-chrome") or shutil.which("chromium")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not chrome and Path(mac).is_file():
        chrome = mac
    return chrome


def screenshot(chrome: str, page: Path, target: Path, width: int, height: int) -> None:
    with tempfile.TemporaryDirectory(prefix="cover-chrome-") as temp:
        command = [
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
            "--allow-file-access-from-files", f"--user-data-dir={temp}",
            f"--window-size={width},{height}", "--force-device-scale-factor=1",
            "--virtual-time-budget=6000", f"--screenshot={target}", page.resolve().as_uri(),
        ]
        result = subprocess.run(command, capture_output=True, timeout=60)
        if result.returncode or not target.is_file():
            raise SystemExit("Chrome screenshot failed; HTML retained.")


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
        target = a.plan.parent / job["output"]
        if job["state"] != "succeeded" or digest(target) != job.get("sha256"):
            p.error("Background missing or changed: " + job["id"])
        dimensions(target)
    chrome = chrome_path(a.chrome)
    if a.png and not chrome:
        raise SystemExit("PNG requires Chrome/Chromium; HTML files will still be written.")

    width, height = plan["pixels"]
    cover_template = (Path(__file__).resolve().parents[1] / "templates/cover.html").read_text(encoding="utf-8")
    cover_paths = []
    covers_dir = a.out / "covers"
    covers_dir.mkdir(parents=True, exist_ok=True)
    for job, variant in zip(plan["jobs"], plan["variants"]):
        page = cover_template
        replacements = {
            "{{BG}}": uri(a.plan.parent / job["output"]),
            "{{TITLE}}": html.escape(variant["title"]),
            "{{SUBTITLE}}": html.escape(variant["subtitle"]),
            "{{TAG}}": html.escape(variant["tag"]),
            "{{CTA}}": html.escape(variant["cta"]),
            "{{INDEX}}": f"0{variant['index']}",
            "{{ANGLE}}": html.escape(variant["angle_label"]),
            "{{STYLE}}": plan["style"],
            "{{PLATFORM}}": html.escape(plan["platform_label"]),
            "{{W}}": str(width),
            "{{H}}": str(height),
            "{{RATIO}}": plan["ratio"],
            "{{ORIENT}}": "wide" if plan["ratio"] == "16:9" else "portrait",
        }
        for key, value in replacements.items():
            page = page.replace(key, value)
        html_path = a.out / f"cover-{variant['index']:02d}.html"
        html_path.write_text(page, encoding="utf-8")
        png_path = covers_dir / f"{variant['index']:02d}.png"
        if a.png:
            screenshot(chrome, html_path, png_path, width, height)
            if dimensions(png_path) != (width, height):
                raise SystemExit(f"Unexpected cover dimensions for {png_path}")
            cover_paths.append(png_path)
        else:
            cover_paths.append(png_path)

    cards = []
    for variant, cover in zip(plan["variants"], cover_paths):
        source = uri(cover) if cover.is_file() else uri(a.plan.parent / plan["jobs"][variant["index"] - 1]["output"])
        cards.append(f"""
        <article class="card">
          <div class="cover {plan['style']} {'wide' if plan['ratio'] == '16:9' else ''}">
            <img src="{source}" alt="{html.escape(variant['title'])}">
          </div>
          <div class="caption"><span>0{variant['index']} / {html.escape(variant['angle_label'])}</span><b>{html.escape(variant['title'])}</b><em>{html.escape(variant['rule'])}</em></div>
        </article>""")
    board_template = (Path(__file__).resolve().parents[1] / "templates/cover-board.html").read_text(encoding="utf-8")
    board = (
        board_template.replace("{{TOPIC}}", html.escape(plan["topic"]))
        .replace("{{META}}", f"{plan['platform_label']} · {plan['ratio']} · {width}×{height} · {plan['style_label']}")
        .replace("{{SAFE}}", html.escape(plan["safe_zone"]))
        .replace("{{CARDS}}", "".join(cards))
        .replace("{{WIDE}}", "wide" if plan["ratio"] == "16:9" else "")
    )
    (a.out / "cover-board.html").write_text(board, encoding="utf-8")

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
        '<rect width="1800" height="1400" fill="#0f1110"/>',
        '<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#f3f0e8">',
        '<text x="64" y="66" font-size="14" letter-spacing="5" fill="#8e9388">YINGMAI / COVER FACTORY</text>',
        f'<text x="64" y="148" font-size="54">{html.escape(plan["topic"])}</text>',
        f'<text x="64" y="188" font-size="18" fill="#9aa094">{html.escape(plan["platform_label"] + " · " + plan["ratio"] + " · " + str(width) + "×" + str(height) + " · " + plan["style_label"])}</text>',
        "</g>",
    ]
    card_w = 520 if plan["ratio"] != "16:9" else 520
    for i, cover in enumerate(cover_paths):
        if not cover.is_file():
            continue
        x = 64 + i * 580
        if plan["ratio"] == "16:9":
            svg.append(f'<image x="{x}" y="260" width="520" height="293" preserveAspectRatio="xMidYMid slice" href="{uri(cover)}"/>')
        else:
            svg.append(f'<image x="{x}" y="260" width="440" height="587" preserveAspectRatio="xMidYMid slice" href="{uri(cover)}"/>')
        svg.append(f'<text x="{x}" y="{890 if plan["ratio"] != "16:9" else 600}" font-size="22">{html.escape(plan["variants"][i]["title"])}</text>')
        svg.append(f'<text x="{x}" y="{922 if plan["ratio"] != "16:9" else 632}" font-size="14" fill="#9aa094">0{plan["variants"][i]["index"]} / {html.escape(plan["variants"][i]["angle_label"])}</text>')
    svg.append('<g font-family="PingFang SC,sans-serif">')
    svg.append(f'<text x="64" y="1120" font-size="14" letter-spacing="3" fill="#8e9388">SAFE ZONE / 版式规则</text>')
    svg.append(f'<text x="64" y="1158" font-size="20" fill="#d9d5c9">{html.escape(plan["safe_zone"])}</text>')
    svg.append('<text x="64" y="1280" font-size="14" letter-spacing="3" fill="#8e9388">WHY THREE</text>')
    svg.append('<text x="64" y="1318" font-size="20" fill="#d9d5c9">悬念 / 数字 / 反常识：三种不同的滑动打断机制，而不是三张同标题换色。</text>')
    svg.append('<text x="1736" y="1350" text-anchor="end" font-size="13" fill="#777d72">3 real backgrounds · zero-typo HTML type · 影脉科技 Harvey AI 工坊</text>')
    svg.append("</g></svg>")
    (a.out / "cover-board.svg").write_text("\n".join(svg), encoding="utf-8")

    if a.png:
        target = (a.out / "cover-board.png").resolve()
        screenshot(chrome, a.out / "cover-board.html", target, 1800, 1400)
        if dimensions(target) != (1800, 1400):
            raise SystemExit("Unexpected board dimensions")
    print(json.dumps({
        "out": str(a.out.resolve()),
        "covers": [str(path) for path in cover_paths],
        "board": str((a.out / "cover-board.png").resolve()) if a.png else None,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
