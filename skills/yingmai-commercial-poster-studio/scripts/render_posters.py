#!/usr/bin/env python3
"""Render three exact-size commercial posters and a 1800x1400 comparison board."""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from audit_posters import digest, dimensions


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
    with tempfile.TemporaryDirectory(prefix="poster-chrome-") as temp:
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
    poster_template = (Path(__file__).resolve().parents[1] / "templates/poster.html").read_text(encoding="utf-8")
    outputs = []
    posters_dir = a.out / "posters"
    posters_dir.mkdir(parents=True, exist_ok=True)
    for job, variant in zip(plan["jobs"], plan["variants"]):
        page = poster_template
        replacements = {
            "{{BG}}": uri(a.plan.parent / job["output"]),
            "{{STYLE}}": variant["style"],
            "{{KICKER}}": html.escape(variant["kicker"]),
            "{{HEADLINE}}": html.escape(variant["headline"]),
            "{{OFFER}}": html.escape(variant["subhead"]),
            "{{DATE}}": html.escape(variant["date"]),
            "{{VENUE}}": html.escape(variant["venue"]),
            "{{CTA}}": html.escape(variant["cta"]),
            "{{FINE}}": html.escape(variant["fineprint"]),
            "{{INDEX}}": f"0{variant['index']}",
            "{{W}}": str(width),
            "{{H}}": str(height),
        }
        for key, value in replacements.items():
            page = page.replace(key, value)
        html_path = a.out / f"poster-{variant['index']:02d}.html"
        html_path.write_text(page, encoding="utf-8")
        png_path = posters_dir / f"{variant['index']:02d}.png"
        if a.png:
            screenshot(chrome, html_path, png_path, width, height)
            if dimensions(png_path) != (width, height):
                raise SystemExit(f"Unexpected poster dimensions for {png_path}")
        outputs.append(png_path)

    cards = []
    for variant, poster in zip(plan["variants"], outputs):
        source = uri(poster) if poster.is_file() else uri(a.plan.parent / plan["jobs"][variant["index"] - 1]["output"])
        cards.append(f"""
        <article class="card">
          <div class="poster {'tall' if height > width else ''}"><img src="{source}" alt="{html.escape(variant['headline'])}"></div>
          <div class="cap"><span>0{variant['index']} / {html.escape(variant['style_label'])}</span><b>{html.escape(variant['headline'])}</b></div>
        </article>""")
    board_template = (Path(__file__).resolve().parents[1] / "templates/poster-board.html").read_text(encoding="utf-8")
    board = (
        board_template.replace("{{EVENT}}", html.escape(plan["event"]))
        .replace("{{META}}", f"{html.escape(plan['date'])} · {html.escape(plan['venue'])} · {plan['size']}")
        .replace("{{CARDS}}", "".join(cards))
        .replace("{{OFFER}}", html.escape(plan["offer"]))
        .replace("{{CTA}}", html.escape(plan["cta"]))
        .replace("{{FINE}}", html.escape(plan["fineprint"]))
    )
    (a.out / "poster-board.html").write_text(board, encoding="utf-8")

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
        '<rect width="1800" height="1400" fill="#f3efe6"/>',
        '<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#201f1b">',
        '<text x="64" y="66" font-size="14" letter-spacing="5" fill="#8b8477">YINGMAI / COMMERCIAL POSTER STUDIO</text>',
        f'<text x="64" y="150" font-size="56">{html.escape(plan["event"])}</text>',
        f'<text x="64" y="192" font-size="19" fill="#6f6a60">{html.escape(plan["date"] + " · " + plan["venue"] + " · " + plan["size"])}</text>',
        "</g>",
    ]
    for i, poster in enumerate(outputs):
        if not poster.is_file():
            continue
        x = 64 + i * 380
        svg.append(f'<image x="{x}" y="250" width="340" height="453" preserveAspectRatio="xMidYMid slice" href="{uri(poster)}"/>')
        svg.append(f'<text x="{x}" y="738" font-size="20">{html.escape(plan["variants"][i]["headline"])}</text>')
        svg.append(f'<text x="{x}" y="768" font-size="13" fill="#8b8477">0{plan["variants"][i]["index"]} / {html.escape(plan["variants"][i]["style_label"])}</text>')
    svg.append('<g font-family="PingFang SC,sans-serif">')
    svg.append('<text x="1240" y="290" font-size="13" letter-spacing="3" fill="#8b8477">OFFER / 优惠信息</text>')
    svg.append(f'<text x="1240" y="334" font-size="28">{html.escape(plan["offer"])}</text>')
    svg.append('<text x="1240" y="404" font-size="13" letter-spacing="3" fill="#8b8477">CTA / 单一行动</text>')
    svg.append(f'<text x="1240" y="448" font-size="28">{html.escape(plan["cta"])}</text>')
    svg.append('<text x="1240" y="518" font-size="13" letter-spacing="3" fill="#8b8477">FINE PRINT / 小字</text>')
    svg.append(f'<foreignObject x="1240" y="540" width="480" height="110"><div xmlns="http://www.w3.org/1999/xhtml" style="font:16px/1.7 PingFang SC,sans-serif;color:#5d584e">{html.escape(plan["fineprint"])}</div></foreignObject>')
    svg.append('<text x="64" y="1150" font-size="13" letter-spacing="3" fill="#8b8477">INFO HIERARCHY / 信息层级</text>')
    svg.append('<text x="64" y="1190" font-size="20">主标题 → 优惠与条件 → 时间 → 地点 → CTA → 小字</text>')
    svg.append('<text x="64" y="1260" font-size="13" letter-spacing="3" fill="#8b8477">WHY THREE</text>')
    svg.append('<text x="64" y="1298" font-size="20">三种商业语气：节日、发布、门店；同一活动信息，不同转化场景。</text>')
    svg.append('<text x="1736" y="1350" text-anchor="end" font-size="13" fill="#8b8477">3 real backgrounds · HTML typography · 影脉科技 Harvey AI 工坊</text>')
    svg.append("</g></svg>")
    (a.out / "poster-board.svg").write_text("\n".join(svg), encoding="utf-8")

    if a.png:
        target = (a.out / "poster-board.png").resolve()
        screenshot(chrome, a.out / "poster-board.html", target, 1800, 1400)
        if dimensions(target) != (1800, 1400):
            raise SystemExit("Unexpected board dimensions")
    print(json.dumps({
        "out": str(a.out.resolve()),
        "posters": [str(path) for path in outputs],
        "board": str((a.out / "poster-board.png").resolve()) if a.png else None,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
