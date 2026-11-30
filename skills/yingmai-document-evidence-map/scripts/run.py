#!/usr/bin/env python3
"""Analyze local JSON or named CSV exports. Python 3.9+, standard library only."""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]


def reject(condition, message):
    if condition:
        raise ValueError(message)


def text(value):
    return str(value if value is not None else "").strip()


def number(value):
    try:
        result = Decimal(text(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid decimal: {value!r}") from exc
    reject(not result.is_finite(), f"Expected a finite decimal: {value!r}")
    return result


def nonnegative(value):
    result = number(value)
    reject(result < 0, f"Expected nonnegative number: {value!r}")
    return result


def day(value):
    return date.fromisoformat(text(value))


def timepoint(value):
    result = datetime.fromisoformat(text(value).replace("Z", "+00:00"))
    reject(result.utcoffset() is None, f"Missing timestamp offset: {value!r}")
    return result.astimezone(timezone.utc)


def ratio(part, total):
    return part / total if total else None


def pct(value):
    return "—" if value is None else f"{value:.1%}"


def dec(value):
    return "—" if value is None else f"{value:.2f}"


def boolean(value):
    t = text(value).casefold()
    reject(t not in {"true", "false"}, f"Expected true/false: {value!r}")
    return t == "true"


def tables(payload, contract):
    data = {}
    reject(not isinstance(payload, dict), "Input must be a JSON object")
    reject(bool(payload.keys() - contract.keys() - {"config"}), "Unknown top-level table or key")
    for name, fields in contract.items():
        rows = payload.get(name)
        reject(not isinstance(rows, list), f"Expected a list for {name}")
        for index, row in enumerate(rows, 1):
            reject(not isinstance(row, dict), f"{name} row {index}: expected an object")
            missing = set(fields) - row.keys()
            reject(bool(missing), f"{name} row {index}: missing {', '.join(sorted(missing))}")
            reject(any(isinstance(row[k], (list, dict)) for k in fields), f"{name} row {index}: expected scalar fields")
        data[name] = rows
    config = payload.get("config", {})
    reject(not isinstance(config, dict), "config must be an object")
    return data, config


def index_unique(rows, *fields):
    result = {}
    for row in rows:
        key = tuple(text(row[field]) for field in fields)
        reject(not all(key), f"Missing identifier in {fields}")
        reject(key in result, f"Repeated key {key}")
        result[key] = row
    return result


def entry(level, *values):
    return [level, *(text(value) for value in values)]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        reject(not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames), f"Missing or duplicate CSV header: {path}")
        rows = list(reader)
        reject(any(None in row or any(v is None for v in row.values()) for row in rows), f"Ragged CSV rows: {path}")
        return rows


def read_inputs(args):
    payload = json.loads(Path(args.input).read_text(encoding="utf-8-sig"), parse_float=Decimal) if args.input else {}
    reject(not isinstance(payload, dict), "Input must be a JSON object")
    for binding in args.table:
        name, separator, raw_path = binding.partition("=")
        reject(not separator or name not in CONTRACT, f"Expected --table NAME=PATH with one of {', '.join(CONTRACT)}")
        reject(name in payload, f"Table already supplied: {name}")
        payload[name] = read_csv(Path(raw_path))
    return payload


def make_html(result, sample):
    styles = {"risk": "需处理", "check": "待核实", "ok": "正常"}
    counts = Counter(row[0] for row in result["rows"])
    cells = "".join(f'<th scope="col">{escape(col)}</th>' for col in result["columns"])
    data_rows = []
    for status, *row in result["rows"]:
        detail = "".join(f'<td>{escape(v) if v else "—"}</td>' for v in row)
        data_rows.append(f'<tr><td><span class="status {status}">{styles[status]}</span></td>{detail}</tr>')
    if not data_rows:
        data_rows.append(f'<tr><td colspan="{len(result["columns"])}">本次输入没有可列示的记录</td></tr>')
    metrics = "".join(f'<div><strong>{counts[key]}</strong><span>{styles[key]}</span></div>' for key in styles)
    template = Template((ROOT / "templates" / "report.html").read_text(encoding="utf-8"))
    return template.substitute(title=escape(TITLE), name=escape(NAME), caption=escape(CAPTION),
                               metrics=metrics, headers=cells, rows="".join(data_rows),
                               source="模拟业务数据 · 由内置脚本运行" if sample else "基于本次提供的输入 · 请按记录定位原始证据")


def main():
    cli = argparse.ArgumentParser(description=CAPTION)
    cli.add_argument("--input", help="JSON input or JSON config alongside named CSV tables")
    cli.add_argument("--table", action="append", default=[], metavar="NAME=CSV")
    cli.add_argument("--output", type=Path, help="Destination for structured JSON")
    cli.add_argument("--html", type=Path, help="Destination for the review report")
    args = cli.parse_args()
    sample = not args.input and not args.table
    try:
        payload = json.loads((ROOT / "assets" / "sample.json").read_text(encoding="utf-8"), parse_float=Decimal) if sample else read_inputs(args)
        data, config = tables(payload, CONTRACT)
        columns = ["状态", *COLUMNS]
        rows = analyze(data, config)
        if any(len(row) != len(columns) or row[0] not in {"ok", "check", "risk"} for row in rows):
            raise RuntimeError("Renderer received an invalid row")
        result = {"skill": NAME, "columns": columns, "rows": rows}
        serialized = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        outputs = [p.resolve() for p in (args.output, args.html) if p]
        inputs = ([Path(args.input).resolve()] if args.input else []) + [Path(b.partition("=")[2]).resolve() for b in args.table]
        reject(len(outputs) != len(set(outputs)) or any(p in inputs for p in outputs), "Use different paths for inputs and outputs")
        html = make_html(result, sample) if args.html else None
        for path, content in [(args.output, serialized), (args.html, html)]:
            if path:
                with path.open("x", encoding="utf-8") as stream:
                    stream.write(content)
        if not args.output:
            sys.stdout.write(serialized)
    except (OSError, ValueError, KeyError, ArithmeticError) as exc:
        cli.exit(2, f"Input or output error: {exc}\n")


NAME = 'yingmai-document-evidence-map'
TITLE = '文档主张与证据对照'
CAPTION = '根据主张表与引用表，定位无引文、反证和来源重复，交付逐条可回查的证据对照表。'
CONTRACT = {'claims': ['id', 'claim'], 'citations': ['claim_id', 'source', 'anchor', 'stance', 'excerpt']}
COLUMNS = ['主张编号', '主张', '独立支持数', '来源锚点', '判定依据']
def analyze(data, cfg):
    claims = index_unique(data["claims"], "id")
    minimum = nonnegative(cfg.get("min_sources", 1))
    reject(minimum < 1 or minimum != int(minimum), "min_sources must be a positive integer")
    citations = defaultdict(list)
    for row in data["citations"]:
        key = (text(row["claim_id"]),)
        reject(key not in claims, f"Unknown claim {key[0]}")
        reject(row["stance"] not in {"supports","contradicts","context"}, f"Unsupported stance for {key[0]}")
        citations[key].append(row)
    results = []
    for key, row in claims.items():
        usable = [c for c in citations[key] if all(text(c[k]) for k in ("source","anchor","excerpt"))]
        support = {text(c["source"]).casefold() for c in usable if c["stance"] == "supports"}
        opposed = any(c["stance"] == "contradicts" for c in usable)
        anchors = sorted({f'{c["source"]} {c["anchor"]}' for c in usable})
        repeated = len(usable) != len({(c["source"],c["anchor"],c["stance"]) for c in usable})
        incomplete = len(usable) != len(citations[key])
        reasons = (["存在反证"] if opposed else []) + (["独立支持不足"] if len(support) < minimum else [])
        if repeated or incomplete:
            reasons.append("重复或缺字段引文需复核")
        results.append(entry("risk" if opposed else "check" if reasons else "ok",
                             key[0], row["claim"], len(support), "；".join(anchors), "；".join(reasons) or "达到证据数量要求"))
    return results


if __name__ == "__main__":
    main()
