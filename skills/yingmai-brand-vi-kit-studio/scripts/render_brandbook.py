#!/usr/bin/env python3
"""Render an editable brand-book HTML/SVG and optional 1800x1400 PNG."""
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
        path = a.plan.parent / job["output"]
        dims(path)
        if job["state"] != "succeeded":
            raise SystemExit("Incomplete mockup: " + job["id"])
    swatches = "".join(
        f'<div class="swatch" style="background:{c["hex"]};color:{"#fff" if c["role"]=="Ink" else "#1d201c"}">'
        f'<b>{html.escape(c["role"])}</b><span>{c["hex"]}</span><small>{html.escape(c["name"])} · {html.escape(c["use"])}</small></div>'
        for c in plan["palette"]
    )
    cards = "".join(
        f'<figure><img alt="{html.escape(j["label"])}" src="{uri(a.plan.parent/j["output"])}">'
        f'<figcaption><span>{html.escape(j["label"])}</span><small>{"已看图复核" if (j.get("visual_review") or {}).get("verdict")=="pass" else "待视觉复核"}</small></figcaption></figure>'
        for j in plan["jobs"]
    )
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
        '<rect width="1800" height="1400" fill="#f4f1ea"/>',
        '<g id="typography" font-family="PingFang SC,Arial" fill="#191c18">',
        f'<text x="66" y="80" font-size="17" letter-spacing="4">BRAND SYSTEM / {html.escape(plan["brand"]["industry"]).upper()}</text>',
        f'<text x="66" y="172" font-size="66" font-family="Songti SC,Georgia">{html.escape(plan["brand"]["name"])}</text>',
        f'<text x="66" y="218" font-size="21">{html.escape(plan["brand"]["style_label"])} · {html.escape(plan["brand"]["positioning"][:48])}</text></g>',
    ]
    for i, job in enumerate(plan["jobs"]):
        svg.append(f'<g id="mockup-{i+1}"><image x="{66+i*570}" y="280" width="540" height="540" href="{uri(a.plan.parent/job["output"])}"/></g>')
    for i, color in enumerate(plan["palette"]):
        svg.append(f'<g id="color-{i+1}"><rect x="{66+i*330}" y="890" width="300" height="150" rx="8" fill="{color["hex"]}"/>'
                   f'<text x="{80+i*330}" y="1080" font-size="19" font-family="Arial">{color["role"]} {color["hex"]}</text></g>')
    svg.append(f'<g id="type-spec" font-family="Arial"><text x="66" y="1170" font-size="21">TYPE / {html.escape(plan["typography"]["chinese"])} + {html.escape(plan["typography"]["english"])}</text>'
               '<text x="66" y="1218" font-size="17">LOGO GRID 8×8 · CLEAR SPACE 1× SYMBOL HEIGHT · MIN 24PX DIGITAL / 18MM PRINT</text></g>')
    svg.append('<text x="66" y="1340" font-family="Arial" font-size="16" fill="#6a7068">AI identity concept · originality and trademark clearance require professional verification · 影脉科技 Harvey AI 工坊</text></svg>')
    template = (Path(__file__).resolve().parents[1] / "templates/brandbook.html").read_text(encoding="utf-8")
    page = (template.replace("{{BRAND}}", html.escape(plan["brand"]["name"]))
            .replace("{{STYLE}}", html.escape(plan["brand"]["style_label"]))
            .replace("{{BRIEF}}", html.escape(plan["brand"]["positioning"]))
            .replace("{{CARDS}}", cards).replace("{{SWATCHES}}", swatches)
            .replace("{{CN_TYPE}}", html.escape(plan["typography"]["chinese"]))
            .replace("{{EN_TYPE}}", html.escape(plan["typography"]["english"])))
    (a.out / "brandbook.html").write_text(page, encoding="utf-8")
    (a.out / "brandbook.svg").write_text("\n".join(svg), encoding="utf-8")
    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready; PNG needs Chrome/Chromium.")
        target = (a.out / "brandbook.png").resolve()
        with tempfile.TemporaryDirectory(prefix="brand-chrome-") as temp:
            command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                       "--allow-file-access-from-files", f"--user-data-dir={temp}", "--window-size=1800,1400",
                       "--force-device-scale-factor=1", "--virtual-time-budget=5000", f"--screenshot={target}",
                       (a.out / "brandbook.html").resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=70)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome render failed; HTML + SVG retained.")
        if dims(target) != (1800, 1400):
            raise SystemExit("Unexpected PNG dimensions")
    print(json.dumps({"out": str(a.out.resolve()), "files": [f.name for f in a.out.iterdir() if f.is_file()],
                      "logo_grid": plan["logo_grid"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
