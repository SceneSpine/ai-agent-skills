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


NAME = 'yingmai-inventory-cover-planner'
TITLE = 'SKU 库存覆盖与补货量'
CAPTION = '按 SKU 和库位计算现货可售天数、预计到货前的缺口，以及目标覆盖期的补货参考量。'
CONTRACT = {'stock': ['sku', 'location', 'on_hand', 'reserved', 'sold', 'window_days', 'lead_days', 'buffer_days', 'inbound_units', 'inbound_days']}
COLUMNS = ['SKU／库位', '可用库存', '日均消耗', '现货覆盖', '前置缺口', '计划期到货', '建议补量', '判断']
def analyze(data, cfg):
    result = []
    for key, row in index_unique(data["stock"], "sku", "location").items():
        on_hand, reserved, sold, window, lead, buffer, inbound = (nonnegative(row[field]) for field in
             ("on_hand","reserved","sold","window_days","lead_days","buffer_days","inbound_units"))
        reject(window == 0, f"{key}: window_days must be positive")
        arrival = nonnegative(row["inbound_days"]) if text(row["inbound_days"]) else None
        reject(inbound > 0 and arrival is None, f"{key}: provide inbound_days")
        available, daily = on_hand - reserved, sold / window
        cover = ratio(max(Decimal(0), available), daily)
        horizon = lead + buffer
        counted = inbound if arrival is not None and arrival <= horizon else Decimal(0)
        arrives_by_lead = bool(counted) and arrival <= lead
        lead_gap = max(Decimal(0), daily * lead - available - (counted if arrives_by_lead else 0))
        if arrives_by_lead and arrival > 0:
            lead_gap = max(lead_gap, daily * arrival - available)
        need = daily * horizon - available - counted
        if counted and arrival > lead:
            need = max(need, daily * arrival - available)
        suggested = int(max(Decimal(0), need).to_integral_value(rounding="ROUND_CEILING")) if daily else None
        reason = "核实零销量" if not daily else "常规补货到达前可能缺货" if lead_gap else "补足安全覆盖期" if suggested else "现阶段覆盖充足"
        level = "risk" if available < 0 or (daily and lead_gap) else "check" if not daily or suggested else "ok"
        if available < 0:
            reason = "预留量超过当前库存"
        result.append(entry(level, " / ".join(key), available, dec(daily), dec(cover),
                            dec(lead_gap) if daily else "—", counted, suggested, reason))
    return result


if __name__ == "__main__":
    main()
