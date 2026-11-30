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


NAME = 'yingmai-crm-pipeline-hygiene'
TITLE = 'CRM 商机漏斗清理'
CAPTION = '核查活跃商机的阶段停留、下一步和预计成交日期，并找出疑似重复记录。'
CONTRACT = {'deals': ['id', 'account', 'opportunity', 'stage', 'stage_since', 'close_date', 'owner', 'next_step']}
COLUMNS = ['商机', '账户／机会', '阶段', '停留天数', '下一步', '发现']
def analyze(data, cfg):
    now = day(cfg["as_of"])
    deals = index_unique(data["deals"], "id")
    def identity(row):
        return tuple(" ".join(text(row[k]).casefold().split()) for k in ("account","opportunity"))
    active = {k:r for k,r in deals.items() if r["stage"] not in {"won","lost"}}
    duplicates = Counter(identity(row) for row in active.values() if all(identity(row)))
    results = []
    for (uid,), row in active.items():
        age = (now - day(row["stage_since"])).days
        reject(age < 0, f"{uid}: stage_since is after as_of")
        overdue = bool(text(row["close_date"])) and day(row["close_date"]) < now
        stalled = age > nonnegative(cfg["stage_max_days"][row["stage"]])
        reasons = (["阶段停滞"] if stalled else []) + (["预计成交日已过"] if overdue else [])
        if not all(identity(row)) or not all(text(row[k]) for k in ("owner","next_step","close_date")):
            reasons.append("补账户、机会或跟进字段")
        if all(identity(row)) and duplicates[identity(row)] > 1:
            reasons.append("同账户同名机会")
        results.append(entry("risk" if overdue or stalled else "check" if reasons else "ok", uid,
                             " / ".join(identity(row)), row["stage"], age, row["next_step"], "；".join(reasons) or "活跃字段齐备"))
    return results


if __name__ == "__main__":
    main()
