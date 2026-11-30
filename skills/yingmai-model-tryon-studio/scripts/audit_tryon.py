#!/usr/bin/env python3
"""Check image integrity, dimensions, reference provenance and recorded visual review."""
from __future__ import annotations
import argparse
import json
import re
import struct
import zlib
from pathlib import Path
from plan_tryon import digest, save

CHECKS=['garment','anatomy','identity','styling']

def dimensions(path):
    b=Path(path).read_bytes()
    if b.startswith(b'\x89PNG\r\n\x1a\n'):
        offset=8;size=None;end=False;compressed=[]
        while offset+12<=len(b):
            n=struct.unpack('>I',b[offset:offset+4])[0]
            typ=b[offset+4:offset+8];payload=b[offset+8:offset+8+n]
            if offset+12+n>len(b): raise ValueError('Truncated PNG')
            crc=struct.unpack('>I',b[offset+8+n:offset+12+n])[0]
            if zlib.crc32(typ+payload)&0xffffffff!=crc: raise ValueError('PNG CRC mismatch')
            if typ==b'IHDR': size=struct.unpack('>II',payload[:8])
            if typ==b'IDAT': compressed.append(payload)
            if typ==b'IEND': end=True;break
            offset+=12+n
        if not size or not end or not compressed: raise ValueError('Incomplete PNG')
        # Header dimensions alone are not sufficient to prove that the raster decodes.
        dec=zlib.decompressobj();limit=size[0]*size[1]*16+size[1]+1024
        raw=dec.decompress(b''.join(compressed),max_length=limit)
        if not dec.eof: raise ValueError('PNG raster is truncated or exceeds declared dimensions')
        return size
    if b.startswith(b'\xff\xd8') and b.endswith(b'\xff\xd9'):
        i=2
        while i<len(b):
            if b[i]!=255: i+=1;continue
            while i<len(b) and b[i]==255: i+=1
            marker=b[i];i+=1
            if marker in (0xd8,0xd9,0x01) or 0xd0<=marker<=0xd7: continue
            n=int.from_bytes(b[i:i+2],'big')
            if marker in (0xc0,0xc1,0xc2):
                h,w=struct.unpack('>HH',b[i+3:i+7]);return w,h
            if n<2: break
            i+=n
    raise ValueError('Unsupported/corrupt raster; use a real PNG or JPEG (convert WebP before importing).')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',required=True,type=Path)
    p.add_argument('--review-job')
    p.add_argument('--verdict',choices=['pass','fail'])
    p.add_argument('--notes',help='Observed comparison against the source; do not claim automatic semantic detection')
    p.add_argument('--checks',nargs='+',choices=CHECKS)
    p.add_argument('--copy',type=Path,help='Optional final listing or consumer-facing copy')
    p.add_argument('--allow-unreviewed',action='store_true',help='Technical audit only; does NOT mean ready to publish')
    a=p.parse_args();plan=json.loads(a.plan.read_text())
    if a.review_job:
        matches=[j for j in plan['jobs'] if j['id']==a.review_job]
        if not matches or not a.verdict or not a.notes or set(a.checks or [])!=set(CHECKS): p.error('Review requires an existing job, verdict, notes and all four --checks')
        j=matches[0];image=a.plan.parent/j['output'];dimensions(image)
        j['visual_review']={'verdict':a.verdict,'checks':a.checks,'notes':a.notes,'image_sha256':digest(image),'review_type':'agent-or-human-visual-comparison'}
        save(a.plan,plan)
    errors=[];pending=[];results=[]
    for ref in plan['reference_images']:
        if not Path(ref['path']).is_file() or digest(ref['path'])!=ref['sha256']: errors.append('Reference missing or changed: '+ref['role'])
    seen=set()
    for j in plan['jobs']:
        f=a.plan.parent/j['output'];row={'job':j['id'],'state':j['state']}
        try:
            if j['state']!='succeeded': raise ValueError('Output not completed')
            w,h=dimensions(f);row['size']=[w,h]
            if min(w,h)<768 or abs(w/h-0.75)>0.012: raise ValueError('Require 3:4, short edge >=768 px')
            sha=digest(f)
            if sha in seen: raise ValueError('Duplicate image used for different jobs')
            seen.add(sha)
            if j.get('sha256')!=sha: raise ValueError('Output changed after generation/import')
            if not (j.get('task_id') or j.get('external_receipt')): raise ValueError('Missing actual generation receipt')
            review=j.get('visual_review') or {}
            if review.get('verdict')=='fail': raise ValueError('Visual review rejected this image')
            if not (review.get('verdict')=='pass' and review.get('image_sha256')==sha and set(review.get('checks',[]))==set(CHECKS)):
                pending.append(j['id'])
        except (ValueError,OSError,struct.error,zlib.error) as e: errors.append(f"{j['id']}: {e}")
        results.append(row)
    if a.copy:
        content=a.copy.read_text()
        for term in ('100%保真','绝对保真','全网第一','永久免积分','包治','零成本生图'):
            if term in content: errors.append('Unsupported marketing claim: '+term)
        if re.search(r'(?:ss_live_|sk-proj-|ghp_)[A-Za-z0-9_-]{12,}',content): errors.append('Potential leaked credential in copy')
    report={'technical_pass':not errors,'ready_to_publish':not errors and not pending,'visual_review_pending':pending,'errors':errors,'images':results,'limits':'Dimensions and checksums are automated. Garment fidelity, anatomy and identity require real visual comparison; JPEG validation checks markers, not a full pixel decode.'}
    save(a.plan.parent/'audit-report.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if errors or (pending and not a.allow_unreviewed): raise SystemExit(1)
if __name__=='__main__': main()
