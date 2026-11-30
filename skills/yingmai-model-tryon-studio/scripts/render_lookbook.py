#!/usr/bin/env python3
"""Produce a self-contained HTML lookbook, layered SVG and optional headless Chrome PNG."""
from __future__ import annotations
import argparse
import base64
import html
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from audit_tryon import dimensions
from plan_tryon import digest

def uri(path):
    b=Path(path).read_bytes();mime='image/png' if b.startswith(b'\x89PNG') else 'image/jpeg'
    return f'data:{mime};base64,'+base64.b64encode(b).decode()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--png',action='store_true')
    p.add_argument('--chrome',help='Optional Chrome/Chromium executable')
    a=p.parse_args();plan=json.loads(a.plan.read_text());a.out.mkdir(parents=True,exist_ok=True)
    jobs=plan['jobs']
    if not 1<=len(jobs)<=3: p.error('Each sheet supports 1–3 jobs; split larger photo suites into separate plans/sheets.')
    for j in jobs:
        path=a.plan.parent/j['output'];dimensions(path)
        if j['state']!='succeeded' or digest(path)!=j.get('sha256'): p.error('Output missing or changed: '+j['id'])
    reference=Path(plan['reference_images'][0]['path']);dimensions(reference)
    lock='原图可见结构为依据\n颜色 · 轮廓 · 纹理\n纽扣 · 口袋 · 五金\n隐藏部位不推断';panels=f'<section class="reference"><img alt="商品参考图" src="{uri(reference)}"><h2>01 / 原始款式参考</h2><p>{lock}</p><div class="status">款式参考 → 分市场试穿</div></section>'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1800" height="1400" viewBox="0 0 1800 1400">','<rect width="1800" height="1400" fill="#eeece7"/>','<g id="typography" font-family="PingFang SC,Microsoft YaHei,sans-serif" fill="#252724"><text x="72" y="90" font-size="20">YINGMAI / MODEL TRY-ON STUDIO</text><text x="72" y="190" font-size="62">同款商品，三种市场表达。</text><text x="72" y="245" font-size="24">原始款式参考 → SceneSpine 参考图生成 → 3:4 商业试穿套图</text></g>',f'<g id="reference"><image x="88" y="320" width="253" height="360" href="{uri(reference)}"/><text x="88" y="728" font-size="22" font-family="sans-serif">原始款式参考</text></g>']
    for i,j in enumerate(jobs):
        label=html.escape(j['label']);source=uri(a.plan.parent/j['output'])
        reviewed=(j.get('visual_review') or {}).get('verdict')=='pass' and (j.get('visual_review') or {}).get('image_sha256')==j.get('sha256')
        panels+=f'<section class="result"><div class="frame"><img alt="{label}" src="{source}"></div><div class="caption"><span>{label}</span><small>{i+2:02d} / 3:4</small></div><p class="note">同款参考 · 分市场造型<br>{"已完成看图复核" if reviewed else "待看图复核 · 预览稿"}</p></section>'
        x=383+i*437
        svg.append(f'<g id="photo-{i+1}"><image x="{x}" y="320" width="411" height="650" preserveAspectRatio="xMidYMid meet" href="{source}"/><text x="{x}" y="1020" font-size="23" font-family="sans-serif">{label}</text></g>')
    svg.append('<g id="disclosure" font-family="sans-serif" font-size="20" fill="#68705d"><text x="72" y="1250">AI 虚拟试穿示意 · 非实拍 / 非尺码测量 · 影脉科技 Harvey AI 工坊</text></g></svg>')
    template=(Path(__file__).resolve().parents[1]/'templates/lookbook.html').read_text()
    page=template.replace('{{TITLE}}','同款商品，三种市场表达。' if len(jobs)==3 else '一张参考图，呈现试穿效果。').replace('{{INTRO}}','从一张商品参考图出发，保留可见款式细节；以市场风格组织模特、光线与搭配。').replace('{{PANELS}}',panels).replace('{{FOOTER}}','参考图锁定 / 三市场棚拍 / HTML + 分层 SVG + PNG')
    (a.out/'lookbook.html').write_text(page);(a.out/'lookbook.svg').write_text('\n'.join(svg))
    if a.png:
        chrome=a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        mac='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not chrome and Path(mac).is_file():chrome=mac
        if not chrome: raise SystemExit('HTML + SVG ready. PNG requires Chrome/Chromium; rerun with --chrome.')
        target=(a.out/'lookbook.png').resolve()
        with tempfile.TemporaryDirectory(prefix='tryon-chrome-') as temp:
            command=[chrome,'--headless=new','--disable-gpu','--no-pdf-header-footer','--hide-scrollbars','--no-sandbox','--allow-file-access-from-files',f'--user-data-dir={temp}','--window-size=1800,1400','--force-device-scale-factor=1','--virtual-time-budget=6000',f'--screenshot={target}',(a.out/'lookbook.html').resolve().as_uri()]
            r=subprocess.run(command,capture_output=True,timeout=55)
            if r.returncode or not target.is_file():raise SystemExit('Chrome PNG failed; HTML + SVG retained.')
        if dimensions(target)!=(1800,1400): raise SystemExit('Unexpected rendered PNG dimensions')
    print(json.dumps({'out':str(a.out.resolve()),'files':[f.name for f in a.out.iterdir() if f.is_file()],'svg_editability':'Photo layers are embedded rasters; typography and layout remain editable.'},ensure_ascii=False))
if __name__=='__main__': main()
