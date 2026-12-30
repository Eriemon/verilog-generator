"""Read supported report sections. Never execute report content or infer results from filenames."""
from decimal import Decimal
import html
import re


def read_metrics(path):
    """Extract one recognized XCRG or Vivado report. Other formats stay author-reviewed."""
    if path.suffix.lower() not in {".rpt", ".html", ".htm", ".txt"}:
        return {}
    with path.open("rb") as stream:
        text = stream.read(2_000_000).decode("utf-8", errors="replace").replace("\r\n", "\n")
    if "Xcrg" in text[:4096]:
        plain = " ".join(html.unescape(re.sub(r"(?is)<(?:script|style).*?</(?:script|style)>|<[^>]+>", " ", text)).split())
        match = re.search(r"Module Summary of ([\w.$-]+) Instance count", plain)
        if match:
            rows, misses = [], {}
            for label, title in (("Statement", "语句"), ("Branch", "分支"), ("Condition", "条件")):
                skip_lines = r"\d+ " if label == "Statement" else ""
                item = re.search(label + r" Coverage Summary for Module [^:]*: .*? " + label +
                                 r" Coverage Score " + skip_lines + r"(-?\d+) (-?\d+) (-?\d+) (-?[\d.]+)", plain)
                if item:
                    rows.append([title, item[2], item[1], item[4] + "%"])
                    misses[title] = item[3]
            toggle = re.search(r"Toggle Coverage Score Total Bits (-?\d+) (-?\d+) (-?[\d.]+)", plain)
            if toggle:
                rows.append(["翻转", toggle[2], toggle[1], toggle[3] + "%"])
            if rows:
                return {"kind": "code", "top": match[1], "rows": rows, "uncovered": misses}
        scores = re.findall(r"Category Expected Uncovered Covered Avg Percent (\d+) Variables (\d+) (\d+) (\d+) ([\d.]+)", plain)
        points = re.findall(r"Summary of Cover Point - ([\w.$-]+) Category Expected Uncovered Covered Percent User Defined Bins (\d+) (\d+) (\d+) ([\d.]+)", plain)
        if len(scores) == 1 and len(points) == int(scores[0][0]) and points:
            return {"kind": "functional", "score": scores[0][-1],
                    "summary": {"total": scores[0][1], "uncovered": scores[0][2], "hit": scores[0][3]},
                    "uncovered": {name: miss for name, _, miss, _, _ in points},
                    "rows": [[name, hit, total, pct+"%"] for name, total, _, hit, pct in points]}
        return {}
    if not re.search(r"\| Tool Version\s*: Vivado ", text):
        return {}
    info = dict(re.findall(r"(?m)^\| (Design State|Design|Command|Device|Speed File)\s*:\s*(.+)$", text))
    state = info.get("Design State", "").strip()
    stage = {"Synthesized": "综合后", "Routed": "布线后"}.get(state)
    if not stage or not all(info.get(k) for k in ("Design", "Device", "Speed File")):
        return {}
    # The timing report separates the package and speed, utilization uses a full part name.
    speed = info["Speed File"].split()[0]
    device = info["Device"].strip().lower().removeprefix("xc").removesuffix(speed).replace("-", "") + speed
    meta = {"stage": stage, "top": info["Design"].strip(), "device": device}
    command = info.get("Command", "")
    if command.startswith("report_utilization "):
        labels = {"Slice LUTs": "LUTs", "CLB LUTs": "LUTs", "Slice Registers": "FFs",
                  "CLB Registers": "FFs", "Block RAM Tile": "BRAMs (36 Kb)", "URAM": "URAMs",
                  "DSPs": "DSPs", "Bonded IOB": "IOBs", "BUFGCTRL": "BUFGs"}
        counts = {}
        for line in text.splitlines():
            cells = [x.strip() for x in line.strip("| ").split("|")]
            key = labels.get(cells[0].rstrip("*"))
            if key and len(cells) >= 5 and all(re.fullmatch(r"\d+(?:\.\d+)?", x) for x in (cells[1], cells[-2])):
                counts.setdefault(key, [cells[1], cells[-2], cells[-1]+"%"])
        if counts:
            return dict(meta, kind="resources", counts=counts)
    if command.startswith("report_timing_summary "):
        row = re.search(r"WNS\(ns\).*WHS\(ns\).*\n[- ]+\n([ \d.\-]+)", text)
        clocks = re.findall(r"(?m)^(\S+)\s+\{[\d.]+ +[\d.]+\} +([\d.]+) +[\d.]+ *\r?$", text)
        checks = dict(re.findall(r"checking (\w+) \((\d+)\)", text))
        if row and len(row[1].split()) >= 8 and all(re.fullmatch(r"-?\d+(?:\.\d+)?", x) for x in row[1].split()):
            values = row[1].split()
            return dict(meta, kind="timing", clocks=clocks, checks=checks,
                        values=[values[i] for i in (0, 1, 2, 4, 5, 6)])
    if command.startswith("report_timing "):
        setup = register_setup(text, command)
        if setup:
            return dict(meta, kind="register", **setup)
    return {}


def register_setup(text, command):
    """Only accept the worst single-cycle same-edge register setup path."""
    if not re.fullmatch(r"report_timing -from \[all_registers\] -to \[all_registers\] -delay_type max(?: -max_paths 1)?(?: -file .+)?\s*", command):
        return {}
    clocks = re.findall(r"rising edge-triggered cell \S+ clocked by (\S+) +\{rise@[\d.]+ns fall@[\d.]+ns period=([\d.]+)ns", text)
    requirement = re.search(r"Requirement:\s+(\d+\.\d+)ns", text)
    slack = re.search(r"Slack \((?:MET|VIOLATED)\)\s*:\s*(-?\d+\.\d+)ns", text)
    if (len(clocks) != 2 or clocks[0] != clocks[1] or not slack or not requirement
            or not re.search(r"Path Type:\s+Setup \(Max", text)
            or requirement[1] != clocks[0][1] or float(requirement[1]) <= 0
            or float(requirement[1]) <= float(slack[1])):
        return {}
    return {"clock": clocks[0][0], "period": requirement[1], "slack": slack[1]}


def table(headers, rows):
    if not rows:
        raise ValueError("所选报告没有对应的可用指标")
    return "\n".join("| " + " | ".join(row) + " |" for row in [headers, [":---:"]*len(headers), *rows])


def coverage_review(metrics, data=None):
    """Collect numeric questions. Never change the original score or the functional verdict."""
    findings = []

    def check(name, item, collected=True, ratio=False):
        if isinstance(item, list):
            for index, child in enumerate(item):
                check(f"{name}[{index}]", child, collected, ratio)
            return
        if not isinstance(item, dict):
            return
        collected = collected and item.get("collected") is not False
        if "method" in item or "weight" in item or "weights" in item:
            ratio = item.get("method") == "ratio" and "weight" not in item and "weights" not in item
        for key, child in item.items():
            if isinstance(child, (dict, list)):
                check(f"{name}.{key}", child, collected, ratio)

        counts = {"hit": item.get("covered", item.get("hit", item.get("hits"))), "total": item.get("total")}
        has_counts = any(k in item for k in ("covered", "hit", "hits", "total", "uncovered"))
        has_percent = "percent" in item or "percentage" in item
        score = item.get("percent", item.get("percentage"))
        if not has_counts and not has_percent:
            return
        reasons = []
        valid = False
        if not collected:
            reasons.append("未采集却有数值")
        if has_counts:
            if "uncovered" in item:
                counts["uncovered"] = item["uncovered"]
            if None in counts.values():
                reasons.append("计数缺失")
            elif not all(re.fullmatch(r"[0-9]{1,20}", str(x)) for x in counts.values()):
                reasons.append("计数无效")
            else:
                counts = {k: int(v) for k, v in counts.items()}
                hit, total = counts["hit"], counts["total"]
                if total == 0:
                    reasons.append("分母为零")
                if hit > total:
                    reasons.append("命中数超过总数")
                if "uncovered" in counts and hit + counts["uncovered"] != total:
                    reasons.append("明细与总数不符")
                valid = not reasons
                if valid and hit == 0:
                    reasons.append("零命中")
        if has_percent:
            value = str(score).strip().removesuffix("%")
            if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
                reasons.append("百分比无效")
            else:
                percent = Decimal(value)
                if not 0 <= percent <= 100:
                    reasons.append("百分比越界")
                elif valid and ratio:
                    # Allow rounding or truncation at the printed decimal place.
                    unit = Decimal(1).scaleb(-len(value.partition(".")[2]))
                    if abs(percent - Decimal(100) * hit / total) >= unit:
                        reasons.append("比例与计数不符")
        if reasons:
            result = {"metric": name, "reasons": reasons}
            if has_counts:
                result.update(counts)
            if has_percent:
                result["percent"] = score
            findings.append(result)

    if metrics.get("kind") in ("code", "functional"):
        for name, hit, total, percent in metrics["rows"]:
            values = {"hit": hit, "total": total, "percent": percent}
            if name in metrics.get("uncovered", {}):
                values["uncovered"] = metrics["uncovered"][name]
            check(name, values, ratio=True)
        if "score" in metrics:
            # Compare counts only. The group score can use weights and goals.
            summary = metrics.get("summary", {})
            check("覆盖组", {**summary, "percent": metrics["score"]})
            if summary and any(sum(int(row[i]) for row in metrics["rows"]) != int(summary[key])
                               for i, key in ((1, "hit"), (2, "total"))):
                findings.append({"metric": "覆盖组", "reasons": ["分组与明细不符"]})
    data = data or {}
    for prefix, source in (("", data), ("simulation.", data.get("simulation"))):
        if isinstance(source, dict):
            for key, item in source.items():
                if key == "coverage" or key.endswith("_coverage"):
                    check(prefix + key, item, source.get("collected") is not False)
    return findings


def comparison(kind, reports):
    """Keep I/O separate and do not silently combine different runs or clock domains."""
    if kind in ("code", "functional"):
        if len(reports) != 1 or reports[0]["kind"] != kind:
            raise ValueError("覆盖率表每次引用一份模块或覆盖组报告")
        result = table(["统计项", "命中数", "总数", "覆盖率"], reports[0]["rows"])
        reviews = coverage_review(reports[0])
        if reviews:
            reasons = dict.fromkeys(reason for row in reviews for reason in row["reasons"])
            result += "\n\n表中存在" + "、".join(reasons) + "的记录。核查时应对照同次运行的原始资料和统计口径。"
        return result
    stages = [s for s in ("综合后", "布线后") if any(r.get("stage") == s for r in reports)]
    data = {(r.get("stage"), r["kind"]):r for r in reports}
    if len({(r.get("top"), r.get("device")) for r in reports}) > 1:
        raise ValueError("顶层或目标器件不一致，不能合并")
    if not stages or len(data) != len(reports):
        raise ValueError("同一阶段请只选一次运行")
    if kind == "timing" and len({tuple(map(tuple,r["clocks"])) for r in reports if r["kind"] == "timing"}) > 1:
        raise ValueError("阶段之间的时钟或周期不一致，请分开分析")
    if kind in ("resources", "io") and all(r["kind"] == "resources" for r in reports):
        rows = []
        labels = ("IOBs", "BUFGs") if kind == "io" else ("LUTs", "FFs", "BRAMs (36 Kb)", "URAMs", "DSPs")
        for label in labels:
            items = [data[s,"resources"]["counts"].get(label) for s in stages]
            if not any(items) and kind == "io":
                continue
            if len({a[1] for a in items if a}) > 1:
                raise ValueError("资源容量不一致，请核实器件")
            unknown = "N/A" if label == "URAMs" and reports[0]["device"].startswith("7") else "未报告"
            rows.append([label, *[a[0] if a else unknown for a in items],
                         *(items[-1][1:] if items[-1] else [unknown, unknown])])
        return table(["资源", *stages, "容量", stages[-1]+"占比"], rows)
    if kind != "timing" or any(r["kind"] not in ("timing", "register") for r in reports):
        raise ValueError("表格类型与报告类型不符")
    columns = []
    for stage in stages:
        summary = data.get((stage, "timing"))
        if not summary:
            raise ValueError("缺少同阶段全设计时序摘要")
        clocks = summary["clocks"]
        path = data.get((stage, "register"), {})
        period = clocks[0][1] if len(clocks) == 1 else None
        checks = summary["checks"]
        complete = all(checks.get(key) == "0" for key in
                       ("no_clock", "unconstrained_internal_endpoints", "no_input_delay", "no_output_delay",
                        "partial_input_delay", "partial_output_delay", "multiple_clock"))
        estimate = "未估算"
        if period and path and (path["clock"], path["period"]) != tuple(clocks[0]):
            raise ValueError("寄存器路径与摘要的时钟或周期不一致")
        if complete and period and path:
            estimate = f'{1000 / (float(period) - float(path["slack"])):.2f}'
        freq = f"{1000/float(period):.3f}" if period and float(period) > 0 else "分时钟域"
        failed = any(float(x) < 0 for x in summary["values"]) or any(float(summary["values"][i]) for i in (2,5))
        status = "存在违例" if failed else "满足" if complete else "约束待核对"
        slack = path.get("slack", "未报告") if period else "分时钟域"
        columns.append([freq, period or "分时钟域", *summary["values"], slack, estimate, status])
    labels = ["目标频率 (MHz)", "时钟周期 (ns)", "WNS (ns)", "TNS (ns)", "建立违例端点", "WHS (ns)", "THS (ns)",
              "保持违例端点", "寄存器间建立裕量 (ns)", "内部估算 Fmax (MHz)", "建立与保持检查"]
    return table(["指标", *stages], list(zip(labels, *columns)))


def expand_metrics(body, evidence):
    """Resolve explicit report selections from the audited inventory only."""
    files = {r["path"]:r for r in evidence["reports"]}
    used = set()
    tops, devices = set(), set()

    def replace(match):
        kind, *paths = [s.strip() for s in match[1].split("|")]
        reports = []
        for path in paths:
            record = files.get(path)
            if not record or not record.get("metrics") or record["conflicts"]:
                raise ValueError("无法采用报告，请复核来源及格式 " + path)
            metrics = record["metrics"]
            if metrics.get("top"):
                tops.add(metrics["top"])
            if metrics.get("device"):
                devices.add(metrics["device"])
            reports.append(metrics)
            used.add(path)
        if len(tops) > 1 or len(devices) > 1:
            raise ValueError("顶层或目标器件不一致，不能合并")
        return comparison(kind, reports)

    chunks = re.split(r"(?ms)(^(?:```|~~~).*?^(?:```|~~~)[ \t]*$)", body)
    for i in range(0, len(chunks), 2):
        chunks[i] = re.sub(r"(?m)^\{\{metrics:([^}\n]+)\}\}[ \t]*$", replace, chunks[i])
    body = "".join(chunks)
    if used:
        if not re.search(r"(?m)^## 附录", body):
            raise ValueError("请在参考资料前加入附录，列出报告来源与复现入口")
        body = re.sub(r"(?m)^(## 附录[^\n]*)$", lambda m: m[0]+"\n\n" + "\n".join(
            f"- `{path}`" for path in sorted(used)), body, count=1)
    return body, used
