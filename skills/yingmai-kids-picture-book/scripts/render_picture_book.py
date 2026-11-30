#!/usr/bin/env python3
"""Render a 12-page bilingual book, a 1800x1400 showcase and an optional PDF."""
from __future__ import annotations

import argparse
import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from audit_picture_book import digest, dimensions


def uri(path: Path) -> str:
    data = path.read_bytes()
    mime = "image/png" if data.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def book_page(page: dict, image: Path | None, total: int) -> str:
    picture = f'<img src="{uri(image)}" alt="{html.escape(page["beat"])}">' if image else ""
    klass = "page illustrated" if image else "page typographic"
    return f"""
    <section class="{klass}">
      {picture}
      <div class="copy">
        <div class="pageno">{page['page']:02d} / {total:02d}</div>
        <p class="zh">{html.escape(page['zh'])}</p>
        <p class="en">{html.escape(page['en'])}</p>
      </div>
    </section>"""


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--png", action="store_true")
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--chrome")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    cover = Path(plan["reference_images"][0]["path"])
    dimensions(cover)
    images = {1: cover}
    for job in plan["jobs"]:
        target = a.plan.parent / job["output"]
        if job["state"] != "succeeded" or digest(target) != job.get("sha256"):
            p.error("Illustration missing or changed: " + job["id"])
        dimensions(target)
        images[job["page"]] = target

    chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not chrome and Path(mac).is_file():
        chrome = mac

    pages_html = "".join(book_page(page, images.get(page["page"]), 12) for page in plan["pages"])
    book_css = """
    @page{size:210mm 210mm;margin:0}
    *{box-sizing:border-box;margin:0;padding:0}
    body{font-family:"PingFang SC","Microsoft YaHei",serif;background:#e8e1d2;color:#2b3029}
    .page{width:210mm;height:210mm;page-break-after:always;position:relative;overflow:hidden;
          background:#fbf7ee;display:flex;flex-direction:column}
    .page.illustrated img{width:100%;height:66%;object-fit:cover}
    .copy{padding:10mm 14mm;flex:1;display:flex;flex-direction:column;justify-content:center}
    .pageno{font:8pt/1 "Helvetica Neue",sans-serif;letter-spacing:2px;color:#9a8f7c;margin-bottom:5mm}
    .zh{font-size:17pt;line-height:1.75;letter-spacing:.5px}
    .en{font-family:Georgia,serif;font-size:11.5pt;line-height:1.7;color:#6f7568;margin-top:5mm;font-style:italic}
    .typographic{background:radial-gradient(circle at 80% 10%,#f3dfb8 0,transparent 38%),#fbf7ee}
    .typographic .zh{font-size:24pt;line-height:1.7}
    .typographic .en{font-size:14pt}
    @media screen{body{padding:24px}.page{margin:0 auto 24px;box-shadow:0 8px 30px rgba(0,0,0,.12)}}
    """
    book = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <title>{html.escape(plan['title_zh'])}</title><style>{book_css}</style></head><body>{pages_html}</body></html>"""
    (a.out / "book.html").write_text(book, encoding="utf-8")

    cards = []
    for page_no in (1, 4, 10):
        page = next(item for item in plan["pages"] if item["page"] == page_no)
        cards.append(f"""
        <article class="spread">
          <div class="pic"><img src="{uri(images[page_no])}" alt="{html.escape(page['beat'])}"></div>
          <div class="txt"><span>PAGE {page_no:02d}</span><b>{html.escape(page['zh'])}</b><em>{html.escape(page['en'])}</em></div>
        </article>""")
    beat_zh = {
        "cover": "封面", "dedication": "扉页", "home": "建立", "problem": "问题",
        "try1": "尝试", "feel": "情绪", "helper": "伙伴", "tool": "方法",
        "breathe": "呼吸", "glow": "解决", "voice": "表达", "goodnight": "晚安",
    }
    chips = "".join(
        f'<i><b>{page["page"]:02d}</b><span>{html.escape(beat_zh.get(page["beat"], page["beat"]))}</span></i>'
        for page in plan["pages"]
    )
    template = (Path(__file__).resolve().parents[1] / "templates/picture-book.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{TITLE}}", html.escape(plan["title_zh"]))
        .replace("{{TITLE_EN}}", html.escape(plan["title_en"]))
        .replace("{{AGE}}", str(plan["age"]))
        .replace("{{MORAL}}", html.escape(plan["moral"]))
        .replace("{{STYLE}}", html.escape(plan["style"]))
        .replace("{{SPREADS}}", "".join(cards))
        .replace("{{CHIPS}}", chips)
    )
    (a.out / "picture-book.html").write_text(page, encoding="utf-8")

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1400" viewBox="0 0 1800 1400">',
        '<rect width="1800" height="1400" fill="#f6f0e3"/>',
        '<g font-family="PingFang SC,Microsoft YaHei,serif" fill="#2b3029">',
        '<text x="68" y="66" font-size="14" letter-spacing="5" fill="#9a8f7c">YINGMAI / KIDS PICTURE BOOK</text>',
        f'<text x="68" y="156" font-size="56">{html.escape(plan["title_zh"])}</text>',
        f'<text x="68" y="196" font-size="22" font-style="italic" fill="#6f7568">{html.escape(plan["title_en"])}</text>',
        f'<text x="68" y="234" font-size="16" fill="#8a806e">{plan["age"]} 岁 · 12 页双语 · {html.escape(plan["style"])}</text>',
        "</g>",
    ]
    for i, page_no in enumerate((1, 4, 10)):
        x = 68 + i * 570
        y = 300
        svg.append(f'<image x="{x}" y="{y}" width="520" height="520" preserveAspectRatio="xMidYMid slice" href="{uri(images[page_no])}"/>')
        item = next(pg for pg in plan["pages"] if pg["page"] == page_no)
        svg.append(f'<text x="{x}" y="{y+560}" font-size="14" fill="#9a8f7c">PAGE {page_no:02d}</text>')
        svg.append(f'<text x="{x}" y="{y+600}" font-size="24" font-family="PingFang SC,serif">{html.escape(item["zh"])}</text>')
        svg.append(f'<text x="{x}" y="{y+634}" font-size="16" font-style="italic" font-family="Georgia,serif" fill="#6f7568">{html.escape(item["en"])}</text>')
    svg.append('<g font-family="PingFang SC,Microsoft YaHei,serif">')
    svg.append('<text x="68" y="1040" font-size="14" letter-spacing="3" fill="#9a8f7c">MORAL / 给家长的一句话</text>')
    svg.append(f'<text x="68" y="1086" font-size="28">{html.escape(plan["moral"])}</text>')
    svg.append('<text x="68" y="1180" font-size="14" letter-spacing="3" fill="#9a8f7c">BILINGUAL PAGES / 12</text>')
    for i, item in enumerate(plan["pages"]):
        col, row = i % 6, i // 6
        svg.append(f'<text x="{68 + col*280}" y="{1220 + row*40}" font-size="15" fill="#4b5148">{item["page"]:02d} · {html.escape(item["zh"][:16])}</text>')
    svg.append('<text x="1732" y="1352" text-anchor="end" font-size="13" fill="#8a806e">3 real illustrations incl. cover · SceneSpine 1K/low · 影脉科技 Harvey AI 工坊</text>')
    svg.append("</g></svg>")
    (a.out / "picture-book.svg").write_text("\n".join(svg), encoding="utf-8")

    if a.pdf:
        if not chrome:
            raise SystemExit("PDF requires Chrome/Chromium; HTML retained.")
        target = (a.out / "picture-book.pdf").resolve()
        with tempfile.TemporaryDirectory(prefix="book-pdf-") as temp:
            command = [
                chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                f"--user-data-dir={temp}", "--no-pdf-header-footer",
                "--virtual-time-budget=8000", f"--print-to-pdf={target}",
                (a.out / "book.html").resolve().as_uri(),
            ]
            result = subprocess.run(command, capture_output=True, timeout=90)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome PDF failed; HTML retained.")
    if a.png:
        if not chrome:
            raise SystemExit("HTML + SVG ready. PNG requires Chrome/Chromium; rerun with --chrome.")
        target = (a.out / "picture-book.png").resolve()
        with tempfile.TemporaryDirectory(prefix="book-png-") as temp:
            command = [
                chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                "--allow-file-access-from-files", f"--user-data-dir={temp}",
                "--window-size=1800,1400", "--force-device-scale-factor=1",
                "--virtual-time-budget=8000", f"--screenshot={target}",
                (a.out / "picture-book.html").resolve().as_uri(),
            ]
            result = subprocess.run(command, capture_output=True, timeout=60)
            if result.returncode or not target.is_file():
                raise SystemExit("Chrome PNG failed; HTML + SVG retained.")
        if dimensions(target) != (1800, 1400):
            raise SystemExit("Unexpected rendered PNG dimensions")
    print(json.dumps({
        "out": str(a.out.resolve()),
        "files": [f.name for f in a.out.iterdir() if f.is_file()],
        "pages": 12,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
