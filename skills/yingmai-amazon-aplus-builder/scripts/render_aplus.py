#!/usr/bin/env python3
"""Normalize an Amazon hero to exact white, render 7 slots, A+ page and showcase."""
from __future__ import annotations
import argparse, base64, html, json, shutil, struct, subprocess, tempfile, zlib
from pathlib import Path

def uri(path: Path) -> str:
    b = path.read_bytes()
    mime = "image/png" if b.startswith(b"\x89PNG") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(b).decode()

def decode_png(path: Path):
    b = path.read_bytes()
    if not b.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit("Amazon hero normalization requires an 8-bit PNG.")
    offset, width, height, color_type, bit_depth, interlace = 8, 0, 0, 0, 0, 0
    compressed = []
    while offset + 12 <= len(b):
        n = struct.unpack(">I", b[offset:offset + 4])[0]
        typ = b[offset + 4:offset + 8]
        payload = b[offset + 8:offset + 8 + n]
        if typ == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", payload)
        elif typ == b"IDAT":
            compressed.append(payload)
        elif typ == b"IEND":
            break
        offset += 12 + n
    if bit_depth != 8 or interlace != 0 or color_type not in (2, 6):
        raise SystemExit("Amazon hero must be 8-bit RGB/RGBA PNG.")
    channels = 4 if color_type == 6 else 3
    raw = zlib.decompress(b"".join(compressed))
    stride = width * channels
    rows, prev, pos = [], bytearray(stride), 0
    for _ in range(height):
        ft = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if ft == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                c = prev[i - channels] if i >= channels else 0
                p = a + prev[i] - c
                pa, pb, pc = abs(p - a), abs(p - prev[i]), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (prev[i] if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        elif ft != 0:
            raise SystemExit("Unsupported PNG filter")
        rows.append(line)
        prev = line
    rgb = []
    for row in rows:
        line = bytearray(width * 3)
        for x in range(width):
            i = x * channels
            r, g, b = row[i], row[i + 1], row[i + 2]
            if channels == 4:
                alpha = row[i + 3] / 255
                r = round(r * alpha + 255 * (1 - alpha))
                g = round(g * alpha + 255 * (1 - alpha))
                b = round(b * alpha + 255 * (1 - alpha))
            line[x * 3:x * 3 + 3] = bytes((r, g, b))
        rgb.append(line)
    return width, height, rgb

def encode_png(path: Path, width: int, height: int, rows) -> None:
    def chunk(typ: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    path.write_bytes(data)

def normalize_main(src: Path, dst: Path) -> None:
    width, height, rows = decode_png(src)
    from collections import deque
    seen = bytearray(width * height)
    queue = deque()
    band = max(2, round(min(width, height) * 0.02))
    for y in range(height):
        for x in range(width):
            i = x * 3
            r, g, b = rows[y][i], rows[y][i + 1], rows[y][i + 2]
            if x < band or x >= width - band or y < band or y >= height - band:
                rows[y][i:i + 3] = b"\xff\xff\xff"
                continue
            if min(r, g, b) >= 238 and max(r, g, b) - min(r, g, b) <= 14:
                if x in (0, width - 1) or y in (0, height - 1):
                    queue.append((x, y))
                    seen[y * width + x] = 1
    while queue:
        x, y = queue.popleft()
        i = x * 3
        rows[y][i:i + 3] = b"\xff\xff\xff"
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height and not seen[ny * width + nx]:
                j = nx * 3
                r, g, b = rows[ny][j], rows[ny][j + 1], rows[ny][j + 2]
                if min(r, g, b) >= 238 and max(r, g, b) - min(r, g, b) <= 14:
                    seen[ny * width + nx] = 1
                    queue.append((nx, ny))
    encode_png(dst, width, height, rows)

def dims(path: Path) -> tuple[int, int]:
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

def render(html_path: Path, png_path: Path, chrome: str, width: int, height: int) -> None:
    with tempfile.TemporaryDirectory(prefix="amazon-chrome-") as temp:
        command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
                   "--allow-file-access-from-files", f"--user-data-dir={temp}",
                   f"--window-size={width},{height}", "--force-device-scale-factor=1",
                   "--virtual-time-budget=4500", f"--screenshot={png_path.resolve()}",
                   html_path.resolve().as_uri()]
        result = subprocess.run(command, capture_output=True, timeout=70)
        if result.returncode or not png_path.is_file():
            raise SystemExit("Chrome render failed: " + html_path.name)
    if dims(png_path) != (width, height):
        raise SystemExit(f"Unexpected dimensions for {png_path.name}: {dims(png_path)}")

def page(template: str, css: str, cls: str, body: str) -> str:
    return template.replace("{{CSS}}", css).replace("{{CLASS}}", cls).replace("{{BODY}}", body)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--png", action="store_true")
    p.add_argument("--chrome")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    slot_dir = a.out / "slots"
    slot_dir.mkdir(exist_ok=True)
    for job in plan["jobs"]:
        dims(a.plan.parent / job["output"])
        if job["state"] != "succeeded":
            raise SystemExit("Incomplete Amazon source: " + job["id"])
    main_src = a.plan.parent / next(j["output"] for j in plan["jobs"] if j["id"] == "main-white")
    life_src = a.plan.parent / next(j["output"] for j in plan["jobs"] if j["id"] == "lifestyle")
    detail_src = a.plan.parent / next(j["output"] for j in plan["jobs"] if j["id"] == "detail-macro")
    normalized = a.out / "main-white-rgb.png"
    normalize_main(main_src, normalized)
    m, lf, dt = uri(normalized), uri(life_src), uri(detail_src)
    template = (Path(__file__).resolve().parents[1] / "templates/listing.html").read_text(encoding="utf-8")
    base_css = """
*{box-sizing:border-box}body{margin:0;font-family:Inter,"PingFang SC",Arial,sans-serif;color:#17191c}
.slot{width:1000px;height:1000px;overflow:hidden;position:relative;background:#fff}
.slot .full{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.slot .contain{position:absolute;left:72px;top:72px;width:856px;height:856px;object-fit:contain}
.slot .wash{position:absolute;inset:0;background:linear-gradient(90deg,rgba(9,12,16,.78) 0%,rgba(9,12,16,.30) 46%,rgba(9,12,16,.02) 72%)}
.copy{position:absolute;left:64px;bottom:78px;width:560px;color:#fff}
.eyebrow{font-size:18px;letter-spacing:.22em;color:#d8b06a;margin-bottom:18px}
.copy h2{font:600 58px/1.05 Georgia,"Songti SC",serif;margin:0 0 18px}.copy p{font-size:22px;line-height:1.55;margin:0;color:#ece8df}
.chip{display:inline-block;margin-top:26px;border:1px solid rgba(255,255,255,.55);padding:10px 16px;font-size:16px;letter-spacing:.08em}
.cream{background:#f5f2ea}.ink{color:#1a1c1e}.pad{padding:70px}
.head{font-size:17px;letter-spacing:.18em;color:#8b6b39;margin-bottom:16px}.pad h2{font:600 56px/1 Georgia,serif;margin:0 0 28px}
.dim{position:absolute;left:560px;top:0;bottom:0;width:1px;background:#d8d1c2}.dimline{position:absolute;left:560px;right:90px;border-top:1px solid #a99a7c}
.dimlabel{position:absolute;left:585px;font-size:18px;color:#635b4e}
.benefits{position:absolute;left:0;right:0;bottom:0;height:372px;background:#fff;padding:34px 56px 40px}
.benefit{display:grid;grid-template-columns:46px 1fr;gap:14px;padding:9px 0;border-top:1px solid #ece9e2;font-size:19px;line-height:1.35}
.num{font:600 17px Georgia,serif;color:#9b7a42}.boxrow{display:flex;gap:22px;margin-top:34px}
.boxitem{width:230px;border:1px solid #e3ded4;border-radius:16px;padding:24px;background:#fbfaf7}.boxitem b{display:block;font-size:19px;margin-top:16px}
body.showcase{width:1800px;height:1400px;padding:54px 58px;background:#f3f0e8}
.sc-head{display:flex;justify-content:space-between;align-items:end;border-bottom:1px solid #d7d0c3;padding-bottom:18px}
.sc-head h1{font:600 52px/1 Georgia,serif;margin:0}.sc-head p{max-width:560px;font-size:16px;line-height:1.6;color:#6d6a63;text-align:right}
.sc-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:18px}.sc-grid img{width:100%;height:auto;aspect-ratio:1/1;object-fit:contain;display:block;background:#fff}
.sc-aplus{margin-top:12px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}.module{background:#131a1d;color:#fff;padding:22px;height:150px}.module:nth-child(2){background:#fff;color:#17191c;border:1px solid #ddd6c8}.module:nth-child(3){background:#9a7a45}
.module b{font:600 24px/1.15 Georgia,serif;display:block;margin-bottom:10px}.module p{font-size:14px;line-height:1.6;margin:0;opacity:.82}
footer{display:flex;justify-content:space-between;margin-top:20px;color:#77736a;font-size:13px;border-top:1px solid #d7d0c3;padding-top:12px}
.grid-note{background:#131a1d;color:#f4f1e9;padding:26px;display:flex;flex-direction:column;justify-content:space-between}.grid-note .gn-k{font:500 48px/1 Georgia,serif;color:#d2b26e;margin-bottom:12px}.grid-note b{font:500 16px/1.2 Inter,Arial;letter-spacing:.12em;display:block;margin-bottom:10px}.grid-note span{display:block;font-size:12px;line-height:1.6;color:#bfb7a8;margin-top:3px}
.bb-close{display:grid;grid-template-columns:1.15fr 1fr;gap:38px;align-items:end;margin-top:12px;border-top:1px solid #d8d1c2;border-bottom:1px solid #d8d1c2;padding:10px 0 8px}.bb-close .k{font-size:12px;letter-spacing:.18em;color:#9a7a45;margin-bottom:6px}.bb-close h3{font-family:Georgia,serif;font-size:28px;line-height:1.15;font-weight:500;margin:0 0 7px}.bb-close p{font-size:13px;line-height:1.6;color:#6d6a63;margin:0;max-width:620px}.bb-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.bb-facts b{display:block;font-family:Georgia,serif;font-size:28px;line-height:1;color:#9a7a45;font-weight:500}.bb-facts span{display:block;font-size:11px;line-height:1.5;color:#6d6a63;margin-top:5px}
"""
    for slot in plan["slots"]:
        n = slot["slot"]
        headline = html.escape(slot["headline"])
        if n == 1:
            body_html = f'<div class="slot"><img class="contain" alt="Amazon main product image" src="{m}"></div>'
        elif n == 2:
            body_html = f'<div class="slot"><img class="full" alt="Lifestyle" src="{lf}"><div class="wash"></div><div class="copy"><div class="eyebrow">02 / LIFESTYLE</div><h2>{headline}</h2><p>{html.escape(slot.get("body", ""))}</p></div></div>'
        elif n == 3:
            body_html = f'<div class="slot"><img class="full" alt="Macro detail" src="{dt}"><div class="wash"></div><div class="copy"><div class="eyebrow">03 / DETAIL</div><h2>{headline}</h2><p>{html.escape(slot.get("body", ""))}</p></div></div>'
        elif n == 4:
            body_html = f'''<div class="slot cream"><div class="pad"><div class="head">04 / DIMENSIONS</div><h2>{headline}</h2><p style="font-size:18px;line-height:1.6;color:#675f51;max-width:820px">{html.escape(slot.get("body", ""))}</p></div><img class="contain" style="left:70px;top:290px;width:590px;height:590px" alt="Product dimensions" src="{m}"><div style="position:absolute;left:700px;top:300px;width:230px;border-top:1px solid #a99a7c;padding-top:14px;font-size:16px;line-height:1.6;color:#635b4e"><b style="display:block;font-size:14px;letter-spacing:.12em;color:#8b6b39;margin-bottom:8px">NO MEASUREMENTS ASSERTED</b>Seller to confirm capacity and dimensions with the supplier.</div></div>'''
        elif n == 5:
            rows = "".join(f'<div class="benefit"><div class="num">0{i+1}</div><div>{html.escape(b)}</div></div>' for i, b in enumerate(plan["benefits"]))
            body_html = f'<div class="slot"><img class="full" alt="Feature detail" src="{dt}"><div class="benefits"><div class="head">05 / WHY IT WORKS</div><div style="font:600 38px/1.1 Georgia,serif;margin-bottom:14px">{headline}</div>{rows}</div></div>'
        elif n == 6:
            body_html = f'<div class="slot"><img class="full" alt="In use" src="{lf}"><div class="wash"></div><div class="copy"><div class="eyebrow">06 / IN USE</div><h2>{headline}</h2><p>{html.escape(slot.get("body", ""))}</p><div class="chip">{html.escape(slot.get("chip", "Scale reference only"))}</div></div></div>'
        else:
            box = plan.get("box_contents") or ["Package contents to be confirmed"]
            box_html = "".join(f'<div class="boxitem"><svg width="42" height="70" viewBox="0 0 42 70"><rect x="7" y="10" width="28" height="55" rx="9" fill="none" stroke="#1e2225" stroke-width="3"/><rect x="12" y="3" width="18" height="12" rx="5" fill="#1e2225"/></svg><b>{html.escape(str(item))}</b></div>' for item in box[:3])
            body_html = f'''<div class="slot"><div class="pad"><div class="head">07 / IN THE BOX</div><h2>{headline}</h2><div class="boxrow">{box_html}</div><p style="font-size:19px;line-height:1.7;color:#6d665a;margin-top:34px">Only seller-confirmed items may be listed. Confirm package contents with the supplier before publishing.</p></div></div>'''
        html_path = slot_dir / f"slot-{n:02d}.html"
        png_path = slot_dir / f"slot-{n:02d}.png"
        html_path.write_text(page(template, base_css, "slot-page", body_html), encoding="utf-8")
        if a.png:
            chrome = a.chrome or shutil.which("google-chrome") or shutil.which("chromium")
            mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
            if not chrome and Path(mac).is_file():
                chrome = mac
            if not chrome:
                raise SystemExit("HTML ready; PNG needs Chrome/Chromium.")
            render(html_path, png_path, chrome, 1000, 1000)
    verified = bool(plan.get("claims_policy", {}).get("seller_verified"))
    cards = "".join(
        f'<div class="card"><b>{html.escape(b)}</b><span>{html.escape("Seller-verified claim." if verified else "Visible detail only; no performance claim.")}</span></div>'
        for b in plan["benefits"][:4]
    )
    verify = ("Seller-verified facts only. Confirm policy, tests and package contents before publishing."
              if verified else
              "SELLER TO VERIFY: capacity, dimensions, material, insulation, leak performance, cup-holder fit and package contents.")
    aplus = f"""<style>
.aplus{{width:970px;height:2400px;overflow:hidden;background:#f4f1e9;color:#17191c;font-family:Inter,"PingFang SC",Arial,sans-serif}}
.aplus .mod{{padding:50px 56px;box-sizing:border-box}}.aplus .dark{{height:620px;background:#11171a;color:#fff;display:flex;flex-direction:column;justify-content:space-between}}
.aplus .kicker{{font-size:14px;letter-spacing:.22em;color:#d2b26e;margin-bottom:14px}}.aplus h2{{font-family:Georgia,serif;font-weight:600;font-size:50px;line-height:1.02;margin:0 0 16px}}
.aplus .body{{font-size:20px;line-height:1.6;color:#d8d2c5;max-width:820px}}.aplus .dark img{{width:100%;height:250px;object-fit:cover;display:block;opacity:.94}}
.aplus .white{{height:540px;background:#fff}}.aplus .sectionhead{{font-size:14px;letter-spacing:.2em;color:#9a7a45;margin-bottom:10px}}
.aplus h3{{font-family:Georgia,serif;font-size:42px;line-height:1.05;margin:0 0 20px;font-weight:600}}
.aplus .grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.aplus .card{{border:1px solid #e2dccf;background:#fbfaf7;padding:18px;min-height:128px}}
.aplus .card b{{display:block;font:600 16px/1.3 Inter,Arial;margin-bottom:8px}}.aplus .card span{{font-size:13px;line-height:1.55;color:#6d665a}}
.aplus .verify{{margin-top:16px;background:#f1ebdf;border-left:4px solid #9a7a45;padding:16px 18px;font-size:14px;line-height:1.55;color:#4f4a40}}
.aplus .warm{{height:1240px;background:#e8e2d4}}.aplus .warm p{{font-size:18px;line-height:1.6;color:#5f5a4f;margin:0 0 18px;max-width:820px}}
.aplus .warm img{{width:100%;height:740px;object-fit:cover;display:block}}.aplus .check{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:18px}}
.aplus .check div{{background:#f7f3eb;padding:16px;border:1px solid #d9d1c1}}.aplus .check b{{display:block;font:600 13px/1.3 Inter,Arial;margin-bottom:6px}}
.aplus .check span{{font-size:11px;line-height:1.5;color:#6d665a;display:block}}.aplus .disclaimer{{margin-top:14px;font-size:11px;line-height:1.5;color:#6d665a}}
</style><div class="aplus">
<section class="dark mod"><div><div class="kicker">A+ / BRAND STORY</div><h2>{html.escape(plan["listing"]["aplus_modules"][0]["headline"])}</h2><p class="body">{html.escape(plan["listing"]["aplus_modules"][0]["body"])}</p></div><img src="{lf}" alt="Lifestyle reference"></section>
<section class="white mod"><div class="sectionhead">FEATURE SYSTEM / SELLER-VERIFIED DETAILS</div><h3>{html.escape(plan["listing"]["aplus_modules"][1]["headline"])}</h3><div class="grid">{cards}</div><div class="verify">{html.escape(verify)}</div></section>
<section class="warm mod"><div class="sectionhead">BEFORE PUBLISHING / SELLER CHECK</div><h3>{html.escape(plan["listing"]["aplus_modules"][2]["headline"])}</h3><p>{html.escape(plan["listing"]["aplus_modules"][2]["body"])}</p><img src="{dt}" alt="Detail reference"><div class="check"><div><b>Capacity &amp; dimensions</b><span>Measure and confirm before adding numbers.</span></div><div><b>Material &amp; finish</b><span>Confirm grade and coating with the supplier.</span></div><div><b>Performance</b><span>Insulation/leak claims require test data.</span></div></div><div class="disclaimer">No competitor claims. No unverified superlatives. This page is not evidence of product performance.</div></section>
</div>"""
    (a.out / "aplus-page.html").write_text(page(template, base_css, "aplus", aplus), encoding="utf-8")
    if a.png:
        render(a.out / "aplus-page.html", a.out / "aplus-page.png", chrome, 970, 2400)
    sc_imgs = "".join(f'<img src="{uri(slot_dir/f"slot-{i:02d}.png")}" alt="Listing slot {i}">' for i in range(1, 8))
    sc_imgs += '<div class="grid-note"><div><div class="gn-k">7/7</div><b>LISTING SLOTS</b></div><div><span>1000×1000 · pure-white hero · 970px A+</span><span>3 sources → 7 slots + 3 A+ modules</span></div></div>'
    modules = "".join(f'<div class="module"><b>{html.escape(m["headline"])}</b><p>{html.escape(m["body"])}</p></div>' for m in plan["listing"]["aplus_modules"])
    closing = ("Visible facts only. Seller must confirm capacity, dimensions, material, insulation, leak performance and package contents."
               if not verified else
               "Seller-verified facts supplied. Confirm policy, tests and package contents before publishing.")
    showcase = f"""<div class="sc-head"><div><div class="eyebrow">AMAZON LISTING SYSTEM / 3 SOURCES → 7 SLOTS</div><h1>{html.escape(plan["brand"])} {html.escape(plan["product"])}</h1></div><p>7 slots: pure-white hero · lifestyle · macro detail · dimensions<br>benefits · in-use · in-box · three A+ modules</p></div><div class="sc-grid">{sc_imgs}</div><div class="sc-aplus">{modules}</div><section class="bb-close"><div><div class="k">3 SOURCES → 7 SLOTS → A+</div><h3>One kit, from hero to A+.</h3><p>{html.escape(closing)}</p></div><div class="bb-facts"><div><b>7</b><span>1000×1000 slots</span></div><div><b>255</b><span>pure-white hero</span></div><div><b>970px</b><span>A+ width</span></div></div></section><footer><span>影脉科技 · Harvey AI 工程与效率工坊</span><span>Images 1000×1000 · A+ 970px · verify policy before publishing</span></footer>"""
    (a.out / "showcase.html").write_text(page(template, base_css, "showcase", showcase), encoding="utf-8")
    if a.png:
        render(a.out / "showcase.html", a.out / "showcase.png", chrome, 1800, 1400)
    print(json.dumps({"out": str(a.out.resolve()), "slots": 7, "paid_sources": 3,
                      "normalized_main": str(normalized), "files": sorted(f.name for f in a.out.iterdir() if f.is_file())}, ensure_ascii=False))

if __name__ == "__main__":
    main()
