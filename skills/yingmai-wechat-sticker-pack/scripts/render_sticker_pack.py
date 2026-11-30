#!/usr/bin/env python3
"""Cut a real 4x4 sheet into 240px cells and render the sticker pack board."""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from audit_sticker_pack import digest, dimensions


def uri(path: Path) -> str:
    data = path.read_bytes()
    mime = "image/png" if data.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def cut_cells(sheet: Path, out_dir: Path, transparent: bool) -> list[Path]:
    ffmpeg = shutil.which("ffmpeg")
    width, height = dimensions(sheet)
    cw, ch = width // 4, height // 4
    out_dir.mkdir(parents=True, exist_ok=True)
    cells = []
    for row in range(4):
        for col in range(4):
            index = row * 4 + col + 1
            target = out_dir / f"{index:02d}.png"
            filters = f"crop={cw}:{ch}:{col*cw}:{row*ch}"
            if transparent:
                filters += ",colorkey=0xffffff:0.10:0.02"
            filters += ",scale=240:240:flags=lanczos"
            if not ffmpeg:
                raise SystemExit("Cell export requires ffmpeg. The sheet and HTML are still usable without it.")
            command = [
                ffmpeg, "-y", "-loglevel", "error", "-i", str(sheet),
                "-vf", filters, "-frames:v", "1", "-pix_fmt", "rgba", str(target),
            ]
            result = subprocess.run(command, capture_output=True, timeout=40)
            if result.returncode or not target.is_file():
                raise SystemExit(f"ffmpeg cell export failed at {index}: {result.stderr.decode()[:200]}")
            if dimensions(target) != (240, 240):
                raise SystemExit(f"Unexpected cell dimensions: {target}")
            cells.append(target)
    return cells


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--png", action="store_true")
    p.add_argument("--opaque", action="store_true", help="Keep the white background instead of chroma-key cutout")
    p.add_argument("--chrome")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    sheet = a.plan.parent / "stickers-sheet.png"
    hero = a.plan.parent / "sticker-hero.png"
    for path in (sheet, hero):
        if not path.is_file():
            p.error("Missing real generated image: " + str(path))
        dimensions(path)
    cells = cut_cells(sheet, a.out / "stickers", transparent=not a.opaque)

    tiles = []
    for item, cell in zip(plan["expressions"], cells):
        reviewed = (next(j for j in plan["jobs"] if j["kind"] == "sheet").get("visual_review") or {}).get("verdict") == "pass"
        tiles.append(f"""
        <figure class="tile">
          <div class="sticker"><img src="{uri(cell)}" alt="{html.escape(item['caption'])}"></div>
          <figcaption><b>{item['caption']}</b><span>{item['index']:02d}</span></figcaption>
        </figure>""")
    template = (Path(__file__).resolve().parents[1] / "templates/sticker-pack.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{PACK}}", html.escape(plan["pack_name"]))
        .replace("{{SUBJECT}}", html.escape(plan["subject"]))
        .replace("{{STYLE}}", html.escape(plan["style"]))
        .replace("{{HERO}}", uri(hero))
        .replace("{{TILES}}", "".join(tiles))
        .replace("{{COUNT}}", str(len(cells)))
    )
    (a.out / "sticker-pack.html").write_text(page, encoding="utf-8")

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
        '<rect width="1800" height="1400" fill="#f4efe4"/>',
        '<g font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#1f2a24">',
        '<text x="64" y="70" font-size="15" letter-spacing="5" fill="#72806e">YINGMAI / WECHAT STICKER PACK</text>',
        f'<text x="64" y="148" font-size="58">{html.escape(plan["pack_name"])}</text>',
        f'<text x="64" y="188" font-size="20" fill="#6b7567">{html.escape(plan["subject"])} · {html.escape(plan["style"])} · 16 枚 · 240×240</text>',
        f'<image x="64" y="250" width="430" height="430" preserveAspectRatio="xMidYMid meet" href="{uri(hero)}"/>',
        '<text x="64" y="730" font-size="16" letter-spacing="3" fill="#72806e">HERO / 主视觉</text>',
        "</g>",
    ]
    for i, (item, cell) in enumerate(zip(plan["expressions"], cells)):
        col, row = i % 4, i // 4
        x, y = 560 + col * 200, 230 + row * 200
        svg.append(f'<image x="{x}" y="{y}" width="168" height="168" preserveAspectRatio="xMidYMid meet" href="{uri(cell)}"/>')
        svg.append(f'<text x="{x+84}" y="{y+192}" text-anchor="middle" font-size="18" font-family="PingFang SC,sans-serif" fill="#1f2a24">{html.escape(item["caption"])}</text>')
        svg.append(f'<text x="{x+84}" y="{y+212}" text-anchor="middle" font-size="11" font-family="Helvetica Neue,sans-serif" fill="#8b9487">{item["index"]:02d}</text>')
    svg.append('<g font-family="PingFang SC,Microsoft YaHei,sans-serif">')
    svg.append('<text x="1400" y="270" font-size="14" letter-spacing="3" fill="#72806e">PACK NOTES</text>')
    svg.append('<text x="1400" y="312" font-size="20">4×4 真实格图</text>')
    svg.append('<text x="1400" y="346" font-size="15" fill="#6b7567">单格 240×240 · PNG</text>')
    svg.append('<text x="1400" y="380" font-size="15" fill="#6b7567">纯白底裁切 · 可去底</text>')
    svg.append('<text x="1400" y="444" font-size="14" letter-spacing="3" fill="#72806e">DELIVERY</text>')
    svg.append('<text x="1400" y="486" font-size="17">真图 + 16 单格 + HTML/SVG</text>')
    svg.append('<text x="64" y="1130" font-size="14" letter-spacing="3" fill="#72806e">CAPTION SET / 文案</text>')
    svg.append(f'<foreignObject x="64" y="1150" width="1640" height="120"><div xmlns="http://www.w3.org/1999/xhtml" style="font:20px/1.8 PingFang SC,sans-serif;color:#3c463d">{html.escape(" · ".join(item["caption"] for item in plan["expressions"]))}</div></foreignObject>')
    svg.append('<text x="1736" y="1350" text-anchor="end" font-size="13" fill="#8b9487">SceneSpine 1K/low · 3 paid images incl. character lock · 影脉科技 Harvey AI 工坊</text>')
    svg.append("</g></svg>")
    (a.out / "sticker-pack.svg").write_text("\n".join(svg), encoding="utf-8")

    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready. PNG requires Chrome/Chromium; rerun with --chrome.")
        target = (a.out / "sticker-pack.png").resolve()
        with tempfile.TemporaryDirectory(prefix="sticker-chrome-") as temp:
            command = [
                chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                "--allow-file-access-from-files", f"--user-data-dir={temp}",
                "--window-size=1800,1400", "--force-device-scale-factor=1",
                "--virtual-time-budget=7000", f"--screenshot={target}",
                (a.out / "sticker-pack.html").resolve().as_uri(),
            ]
            result = subprocess.run(command, capture_output=True, timeout=60)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome PNG failed; HTML + SVG retained.")
        if dimensions(target) != (1800, 1400):
            raise SystemExit("Unexpected rendered PNG dimensions")
    print(json.dumps({
        "out": str(a.out.resolve()),
        "cells": len(cells),
        "files": [f.name for f in a.out.iterdir() if f.is_file()],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
