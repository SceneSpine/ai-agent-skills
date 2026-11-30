#!/usr/bin/env python3
"""Render a self-contained interior proposal, layered SVG and optional 1800x1400 PNG."""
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
        if marker in (0xD8, 0xD9):
            i += 2
            continue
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
    source = Path(plan["reference_images"][0]["path"])
    for job in plan["jobs"]:
        dims(a.plan.parent / job["output"])
        if job["state"] != "succeeded":
            raise SystemExit("Incomplete job: " + job["id"])
    panels = f"""<section class="before"><div class="tag">01 / ORIGINAL SHELL</div>
<img alt="原始户型" src="{uri(source)}"><h2>原始空间</h2><p>{html.escape(plan['geometry_lock'])}</p></section>"""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
           '<rect width="1800" height="1400" fill="#efede7"/>',
           '<g id="typography" font-family="PingFang SC,Microsoft YaHei,Arial" fill="#222520">',
           '<text x="70" y="82" font-size="19" letter-spacing="3">YINGMAI / INTERIOR VISUALIZER</text>',
           '<text x="70" y="176" font-size="56">结构不变，气质重写。</text>',
           '<text x="70" y="226" font-size="22">户型锁定 · 三种软装方向 · 实景光感提案</text></g>',
           f'<g id="source"><image x="70" y="286" width="400" height="300" href="{uri(source)}"/>',
           '<text x="70" y="626" font-size="20" font-family="Arial">SOURCE / 原始空间</text></g>']
    for index, job in enumerate(plan["jobs"][:3]):
        photo = uri(a.plan.parent / job["output"])
        label = html.escape(job["label"])
        reviewed = (job.get("visual_review") or {}).get("verdict") == "pass"
        panels += f"""<section><div class="tag">0{index+2} / {label}</div>
<img alt="{label}" src="{photo}"><h2>{label}</h2>
<p>墙体、门窗、天花与机位保持一致；仅在原空间内替换软装、材质与光线。</p>
<small>{"已对照原图完成几何复核" if reviewed else "待视觉复核 · 预览稿"}</small></section>"""
        x = 520 + index * 417
        svg += [f'<g id="scheme-{index+1}"><image x="{x}" y="286" width="387" height="290" href="{photo}"/>',
                f'<text x="{x}" y="626" font-size="20" font-family="Arial">{label}</text></g>']
    svg += ['<g id="palette" font-family="Arial" fill="#4f574c">',
            '<text x="70" y="800" font-size="18">GEOMETRY LOCK / CAMERA LOCK / MATERIAL STUDY</text>',
            '<text x="70" y="850" font-size="17">Source photo → geometry-aware edit → visual comparison → proposal sheet</text></g>',
            '<g id="disclosure" font-family="Arial" font-size="18" fill="#6e756b">',
            '<text x="70" y="1320">AI interior concept visualization · not a construction drawing · 影脉科技 Harvey AI 工坊</text></g></svg>']
    template = (Path(__file__).resolve().parents[1] / "templates/proposal.html").read_text(encoding="utf-8")
    page = (template.replace("{{TITLE}}", "结构不变，气质重写。")
            .replace("{{INTRO}}", plan["brief"])
            .replace("{{PANELS}}", panels)
            .replace("{{FOOTER}}", "户型结构锁定 / 三种软装方向 / HTML + 分层 SVG + PNG"))
    (a.out / "proposal.html").write_text(page, encoding="utf-8")
    (a.out / "proposal.svg").write_text("\n".join(svg), encoding="utf-8")
    if a.png:
        chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not chrome and Path(mac).is_file():
            chrome = mac
        if not chrome:
            raise SystemExit("HTML + SVG ready; PNG needs Chrome/Chromium.")
        target = (a.out / "proposal.png").resolve()
        with tempfile.TemporaryDirectory(prefix="interior-chrome-") as temp:
            command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                       "--no-sandbox", "--allow-file-access-from-files", f"--user-data-dir={temp}",
                       "--window-size=1800,1400", "--force-device-scale-factor=1",
                       "--virtual-time-budget=5000", f"--screenshot={target}",
                       (a.out / "proposal.html").resolve().as_uri()]
            result = subprocess.run(command, capture_output=True, timeout=70)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome render failed; HTML + SVG retained.")
        if dims(target) != (1800, 1400):
            raise SystemExit("Unexpected proposal PNG dimensions")
    print(json.dumps({"out": str(a.out.resolve()), "files": [f.name for f in a.out.iterdir() if f.is_file()],
                      "svg_editability": "Text/layout editable; photo layers remain embedded rasters."}, ensure_ascii=False))

if __name__ == "__main__":
    main()
