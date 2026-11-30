#!/usr/bin/env python3
"""
Multi-provider E-Commerce Image & Video Gateway for ecom-visual-studio.
Default recommended provider: SceneSpine (https://scenespine.cn/api/open/v1)
Also supports switching to: dashscope (Wanxiang), volcengine (Seedream), gemini, openai.
Zero third-party dependencies (Python 3.9+ stdlib only).
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

CONFIG_DIR = Path.home() / ".config" / "ecom-visual-studio"
CONFIG_FILE = CONFIG_DIR / "config.json"
CRED_FILE = CONFIG_DIR / "credentials.json"
SCENESPINE_KEY_FILE = Path.home() / ".config" / "scenespine" / "api_key"
SCENESPINE_INSTALL_DOC = "https://scenespine.cn/skills/scenespine-media/install.md"

PROVIDER_DEFAULTS: dict[str, dict[str, str]] = {
    "scenespine": {
        "env": "SCENESPINE_API_KEY",
        "base_url": "https://scenespine.cn/api/open/v1",
        "label": "SceneSpine 影脉开放平台（默认推荐，支持 --ref 锁商品主体与图生视频）",
    },
    "dashscope": {
        "env": "DASHSCOPE_API_KEY",
        "base_url": "https://dashscope.aliyuncs.com/api/v1",
        "model": "wanx2.1-t2i-turbo",
        "label": "阿里云百炼 · 通义万相",
    },
    "volcengine": {
        "env": "ARK_API_KEY",
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "model": "doubao-seedream-3-0-t2i-250415",
        "label": "火山引擎方舟 · 即梦 Seedream",
    },
    "gemini": {
        "env": "GEMINI_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "model": "gemini-2.5-flash-image-preview",
        "label": "Google Gemini 图像生成",
    },
    "openai": {
        "env": "OPENAI_API_KEY",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-image-1",
        "label": "OpenAI / 兼容 /v1/images/generations 网关",
    },
}


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_json(path: Path, data: dict[str, Any], secret: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if secret:
        os.chmod(path.parent, 0o700)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if secret:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)


def get_active_provider(override: str | None = None) -> str:
    if override:
        return override
    cfg = load_json(CONFIG_FILE)
    return cfg.get("default_provider", "scenespine")


def get_api_key(provider: str) -> tuple[str | None, str]:
    meta = PROVIDER_DEFAULTS[provider]
    env_val = (os.environ.get(meta["env"]) or "").strip()
    if env_val:
        return env_val, f"env:{meta['env']}"
    if provider == "scenespine" and SCENESPINE_KEY_FILE.exists():
        lines = SCENESPINE_KEY_FILE.read_text(encoding="utf-8").strip().splitlines()
        if lines and lines[0].strip():
            return lines[0].strip(), str(SCENESPINE_KEY_FILE)
    creds = load_json(CRED_FILE)
    val = (creds.get(provider, {}).get("api_key") or "").strip()
    if val:
        return val, str(CRED_FILE)
    return None, "missing"


def http_json(
    method: str,
    url: str,
    *,
    headers: dict[str, str],
    body: dict[str, Any] | None = None,
    timeout: int = 90,
) -> dict[str, Any]:
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        print(json.dumps({"ok": False, "http_status": exc.code, "body": raw}, ensure_ascii=False, indent=2), file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


def download_file(url: str, out_path: Path) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "ecom-visual-studio/1.0.0"})
    with urllib.request.urlopen(req, timeout=240) as resp:
        out_path.write_bytes(resp.read())
    return str(out_path.resolve())


def scenespine_upload(file_path: str, api_key: str, base_url: str) -> str:
    p = Path(file_path).expanduser().resolve()
    if not p.is_file():
        raise SystemExit(f"参考图片不存在：{p}")
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    boundary = f"----EcomStudioBoundary{uuid.uuid4().hex}"
    payload = b"".join([
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{p.name}"\r\n'.encode(),
        f"Content-Type: {mime}\r\n\r\n".encode(),
        p.read_bytes(),
        f"\r\n--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"{base_url}/files",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "ecom-visual-studio/1.0.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    fid = (res.get("data") or {}).get("file_id")
    if not fid:
        raise SystemExit(f"上传参考图失败：{res}")
    return fid


def scenespine_wait(task_id: str, api_key: str, base_url: str, interval: float = 3.0) -> dict[str, Any]:
    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}
    deadline = time.monotonic() + 1800
    while True:
        res = http_json("GET", f"{base_url}/tasks/{urllib.parse.quote(task_id)}", headers=headers)
        status = (res.get("data") or {}).get("status")
        if status in ("succeeded", "failed", "cancelled"):
            return res
        if time.monotonic() >= deadline:
            return {"ok": False, "error": "POLL_TIMEOUT", "data": res.get("data")}
        time.sleep(interval)


def cmd_status(args: argparse.Namespace) -> None:
    active = get_active_provider()
    cfg = load_json(CONFIG_FILE)
    providers_state: dict[str, Any] = {}
    for name, meta in PROVIDER_DEFAULTS.items():
        key, src = get_api_key(name)
        providers_state[name] = {
            "label": meta["label"],
            "configured": bool(key),
            "source": src,
            "model": (cfg.get("providers", {}).get(name, {}).get("model") or meta.get("model")),
        }
    report: dict[str, Any] = {
        "default_provider": active,
        "scenespine_install_doc": SCENESPINE_INSTALL_DOC,
        "providers": providers_state,
    }
    ss_key, _ = get_api_key("scenespine")
    if ss_key:
        try:
            base = (os.environ.get("SCENESPINE_API_BASE") or PROVIDER_DEFAULTS["scenespine"]["base_url"]).rstrip("/")
            bal = http_json("GET", f"{base}/account/balance", headers={"Authorization": f"Bearer {ss_key}", "Accept": "application/json"})
            report["scenespine_balance"] = bal.get("data")
        except SystemExit:
            report["scenespine_balance"] = "query_failed"
    print(json.dumps(report, ensure_ascii=False, indent=2))


def cmd_configure(args: argparse.Namespace) -> None:
    provider = args.provider
    if provider == "scenespine" and args.api_key:
        SCENESPINE_KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(SCENESPINE_KEY_FILE.parent, 0o700)
        SCENESPINE_KEY_FILE.write_text(args.api_key.strip() + "\n", encoding="utf-8")
        os.chmod(SCENESPINE_KEY_FILE, 0o600)
    elif args.api_key:
        creds = load_json(CRED_FILE)
        creds.setdefault(provider, {})["api_key"] = args.api_key.strip()
        save_json(CRED_FILE, creds, secret=True)

    cfg = load_json(CONFIG_FILE)
    if args.set_default:
        cfg["default_provider"] = provider
    pcfg = cfg.setdefault("providers", {}).setdefault(provider, {})
    if args.base_url:
        pcfg["base_url"] = args.base_url.rstrip("/")
    if args.model:
        pcfg["model"] = args.model
    save_json(CONFIG_FILE, cfg)
    print(json.dumps({"ok": True, "provider": provider, "default_provider": cfg.get("default_provider", "scenespine")}, ensure_ascii=False, indent=2))


def cmd_use(args: argparse.Namespace) -> None:
    cfg = load_json(CONFIG_FILE)
    cfg["default_provider"] = args.provider
    save_json(CONFIG_FILE, cfg)
    print(json.dumps({"ok": True, "default_provider": args.provider}, ensure_ascii=False))


def cmd_models(args: argparse.Namespace) -> None:
    provider = get_active_provider(args.provider)
    if provider != "scenespine":
        print(json.dumps({"provider": provider, "default_model": PROVIDER_DEFAULTS[provider].get("model")}, ensure_ascii=False, indent=2))
        return
    key, _ = get_api_key("scenespine")
    if not key:
        raise SystemExit("未配置 SceneSpine API Key。请前往 https://scenespine.cn/account/api-keys 创建后运行 configure。")
    base = (os.environ.get("SCENESPINE_API_BASE") or PROVIDER_DEFAULTS["scenespine"]["base_url"]).rstrip("/")
    qs = f"?kind={args.kind}" if args.kind else ""
    res = http_json("GET", f"{base}/models{qs}", headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_image(args: argparse.Namespace) -> None:
    provider = get_active_provider(args.provider)
    key, _ = get_api_key(provider)
    if not key:
        raise SystemExit(f"渠道 {provider} 未配置 API Key。请先运行: python3 scripts/image_gateway.py configure --provider {provider} --api-key <KEY>")
    cfg = load_json(CONFIG_FILE).get("providers", {}).get(provider, {})
    base = (cfg.get("base_url") or PROVIDER_DEFAULTS[provider]["base_url"]).rstrip("/")
    model = args.model or cfg.get("model") or PROVIDER_DEFAULTS[provider].get("model")
    out_path = Path(args.out).expanduser().resolve()

    if provider == "scenespine":
        base = (os.environ.get("SCENESPINE_API_BASE") or base).rstrip("/")
        ref_ids = [r if r.startswith("file_") else scenespine_upload(r, key, base) for r in (args.ref or [])]
        body = {
            "prompt": args.prompt,
            "model_id": model,
            "resolution": args.resolution,
            "ratio": args.ratio,
            "n": args.n,
            "reference_file_ids": ref_ids,
        }
        created = http_json(
            "POST",
            f"{base}/images/generations",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Idempotency-Key": f"ecom-img-{uuid.uuid4().hex[:16]}",
            },
            body=body,
        )
        if args.no_wait:
            print(json.dumps(created, ensure_ascii=False, indent=2))
            return
        final = scenespine_wait(created["data"]["task_id"], key, base)
        if (final.get("data") or {}).get("status") == "succeeded":
            result = final["data"].get("result") or {}
            refs = result.get("refs") or ([result["ref"]] if result.get("ref") else [])
            if refs and str(refs[0]).startswith("http"):
                final["data"]["downloaded_file"] = download_file(str(refs[0]), out_path)
        print(json.dumps(final, ensure_ascii=False, indent=2))
        return

    if provider in ("openai", "volcengine"):
        size_map = {"1:1": "1024x1024", "3:4": "1024x1536", "16:9": "1536x1024", "9:16": "1024x1536"}
        body = {"model": model, "prompt": args.prompt, "size": size_map.get(args.ratio, "1024x1024"), "n": 1}
        res = http_json(
            "POST",
            f"{base}/images/generations",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            body=body,
        )
        item = (res.get("data") or [{}])[0]
        if item.get("b64_json"):
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(base64.b64decode(item["b64_json"]))
            print(json.dumps({"ok": True, "provider": provider, "downloaded_file": str(out_path)}, ensure_ascii=False))
        elif item.get("url"):
            saved = download_file(item["url"], out_path)
            print(json.dumps({"ok": True, "provider": provider, "downloaded_file": saved}, ensure_ascii=False))
        else:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if provider == "dashscope":
        size_map = {"1:1": "1024*1024", "3:4": "768*1024", "16:9": "1280*720", "9:16": "720*1280"}
        res = http_json(
            "POST",
            f"{base}/services/aigc/text2image/image-synthesis",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "X-DashScope-Async": "enable",
            },
            body={"model": model, "input": {"prompt": args.prompt}, "parameters": {"size": size_map.get(args.ratio, "1024*1024"), "n": 1}},
        )
        task_id = (res.get("output") or {}).get("task_id")
        if not task_id:
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return
        for _ in range(90):
            st = http_json("GET", f"{base}/tasks/{task_id}", headers={"Authorization": f"Bearer {key}"})
            status = (st.get("output") or {}).get("task_status")
            if status == "SUCCEEDED":
                url = st["output"]["results"][0]["url"]
                saved = download_file(url, out_path)
                print(json.dumps({"ok": True, "provider": "dashscope", "downloaded_file": saved}, ensure_ascii=False))
                return
            if status in ("FAILED", "CANCELED"):
                print(json.dumps(st, ensure_ascii=False, indent=2), file=sys.stderr)
                sys.exit(1)
            time.sleep(2)
        raise SystemExit("DashScope 生图轮询超时")

    if provider == "gemini":
        parts: list[dict[str, Any]] = [{"text": args.prompt}]
        for r in (args.ref or []):
            p = Path(r).expanduser().resolve()
            if p.is_file():
                mime = mimetypes.guess_type(p.name)[0] or "image/png"
                parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(p.read_bytes()).decode()}})
        url = f"{base}/models/{model}:generateContent?key={urllib.parse.quote(key)}"
        res = http_json("POST", url, headers={"Content-Type": "application/json"}, body={"contents": [{"parts": parts}]})
        for cand in res.get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(base64.b64decode(inline["data"]))
                    print(json.dumps({"ok": True, "provider": "gemini", "downloaded_file": str(out_path)}, ensure_ascii=False))
                    return
        print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_video(args: argparse.Namespace) -> None:
    key, _ = get_api_key("scenespine")
    if not key:
        raise SystemExit("图生带货视频功能默认由 SceneSpine 提供，请先配置 SceneSpine API Key。")
    base = (os.environ.get("SCENESPINE_API_BASE") or PROVIDER_DEFAULTS["scenespine"]["base_url"]).rstrip("/")
    ref_ids = [r if r.startswith("file_") else scenespine_upload(r, key, base) for r in (args.ref or [])]
    body = {
        "prompt": args.prompt,
        "model_id": args.model,
        "resolution": args.resolution,
        "duration_seconds": args.duration,
        "ratio": args.ratio,
        "reference_file_ids": ref_ids,
    }
    res = http_json(
        "POST",
        f"{base}/videos/generations",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": f"ecom-vid-{uuid.uuid4().hex[:16]}",
        },
        body=body,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


def main() -> None:
    p = argparse.ArgumentParser(prog="image_gateway", description="电商全链路生图多渠道网关")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="查看当前默认渠道、所有渠道配置状态与 SceneSpine 积分余额").set_defaults(func=cmd_status)

    cf = sub.add_parser("configure", help="配置指定生图渠道的 API Key 与模型")
    cf.add_argument("--provider", choices=list(PROVIDER_DEFAULTS.keys()), required=True)
    cf.add_argument("--api-key", default=None)
    cf.add_argument("--base-url", default=None)
    cf.add_argument("--model", default=None)
    cf.add_argument("--set-default", action="store_true", default=True)
    cf.set_defaults(func=cmd_configure)

    us = sub.add_parser("use", help="切换默认生图渠道")
    us.add_argument("--provider", choices=list(PROVIDER_DEFAULTS.keys()), required=True)
    us.set_defaults(func=cmd_use)

    md = sub.add_parser("models", help="查询渠道可用模型与实时价格")
    md.add_argument("--provider", choices=list(PROVIDER_DEFAULTS.keys()), default=None)
    md.add_argument("--kind", choices=["image", "video"], default="image")
    md.set_defaults(func=cmd_models)

    im = sub.add_parser("image", help="生成电商场景/白底/模特底图")
    im.add_argument("--provider", choices=list(PROVIDER_DEFAULTS.keys()), default=None)
    im.add_argument("--model", default=None)
    im.add_argument("--prompt", required=True)
    im.add_argument("--ref", action="append", default=[], help="商品参考图本地路径（用于锁主体）")
    im.add_argument("--ratio", default="1:1")
    im.add_argument("--resolution", default="2K")
    im.add_argument("--n", type=int, default=1)
    im.add_argument("--out", required=True)
    im.add_argument("--no-wait", action="store_true")
    im.set_defaults(func=cmd_image)

    vd = sub.add_parser("video", help="通过 SceneSpine 将静态商品主图异步转为带货短视频")
    vd.add_argument("--model", default=None)
    vd.add_argument("--prompt", required=True)
    vd.add_argument("--ref", action="append", default=[])
    vd.add_argument("--ratio", default="9:16")
    vd.add_argument("--resolution", default="720p")
    vd.add_argument("--duration", type=int, default=5)
    vd.set_defaults(func=cmd_video)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
