"""Collect candidate simulations with the existing case contract, then score their output traces."""
from copy import deepcopy
from fractions import Fraction

from .search import active_sample, number


def collect(spec, variants, simulate):
    """Template for project models. simulate(case, variant) starts fresh and yields one dict per cycle."""
    from verilog_generator.models.golden import cases_for

    _, cases, _ = cases_for(spec)
    candidates = []
    for variant in variants:
        trace = []
        for case in cases:
            stimulus = deepcopy({k: v for k, v in case.items() if k != "checks"})
            rows = [dict(row) for row in simulate(stimulus, deepcopy(variant))]
            if len(rows) != len(case["inputs"]):
                raise ValueError(f"{case['id']} 候选模型拍数与输入不一致")
            trace.extend({"case": case["id"], "cycle": i, "outputs": row} for i, row in enumerate(rows))
        candidates.append({"name": variant["name"], "widths": variant["widths"], "trace": trace})
    return candidates


def evaluate(config, trace, ports, checked):
    """Compare whole designs on the same clock edges. Only declared data tolerances may differ."""
    limits = config["limits"]
    choices = config["candidates"]
    if not isinstance(limits, dict) or not isinstance(choices, list) or not choices or not trace:
        raise ValueError("需要逐输出误差限 limits、非空候选 candidates 和 golden 轨迹")
    thresholds = {}
    guards = {p["valid_when"]["port"] for p in ports.values() if "valid_when" in p}
    for pin, limit in limits.items():
        if pin not in ports or ports[pin].get("kind") != "data" or pin in guards:
            raise ValueError(f"{pin} 不是可量化数据输出")
        thresholds[pin] = number(limit)
        if thresholds[pin] < 0:
            raise ValueError("输出误差限必须非负")
    results = []
    names = set()
    stages = None
    for candidate in choices:
        name, widths, rows = (candidate[k] for k in ("name", "widths", "trace"))
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("候选名称为空或重复")
        names.add(name)
        if (not isinstance(widths, dict) or not widths or
                any(not k.strip() or type(w) is not int or w < 1 for k, w in widths.items()) or
                (stages is not None and widths.keys() != stages)):
            raise ValueError("各候选须提供同一组内部信号的正整数位宽")
        stages = widths.keys()
        if not isinstance(rows, list) or len(rows) != len(trace):
            raise ValueError(f"{name} 候选拍数与 golden 不一致")
        peak = {pin: Fraction(0) for pin in thresholds}
        counts = dict.fromkeys(thresholds, 0)
        failure = None
        for ref, row in zip(trace, rows):
            key = ref["case"], ref["cycle"]
            expected, actual = ref["outputs"], row["outputs"]
            if (type(row["cycle"]) is not int or (row["case"], row["cycle"]) != key
                    or not isinstance(actual, dict) or actual.keys() != expected.keys()):
                raise ValueError(f"{name} 场景、拍号或输出端口不匹配：{key}")
            for pin, value in expected.items():
                guard = ports[pin].get("valid_when")
                if not active_sample(ref, pin, guard, checked):
                    continue
                observed = actual[pin]
                if pin in thresholds:
                    if type(value) is not int or type(observed) is not int:
                        raise ValueError(f"{pin} 在 {key} 上须提供同一编码的有效整数码")
                    error = abs(observed - value)
                    peak[pin] = max(peak[pin], error)
                    counts[pin] += 1
                    matches = error <= thresholds[pin]
                else:
                    matches = type(observed) is type(value) and observed == value
                if not matches and failure is None:
                    failure = {"case": key[0], "cycle": key[1], "port": pin,
                               "expected": value, "actual": observed}
        if not all(counts.values()):
            raise ValueError("至少一个待比较输出没有有效样本，不能判定合格")
        results.append({"name": name, "widths": widths, "bits": sum(widths.values()),
                        "max_abs_error": {k: str(v) for k, v in peak.items()}, "counts": counts,
                        "passed": failure is None, "first_failure": failure})
    best = min((r for r in results if r["passed"]), key=lambda r: r["bits"], default=None)
    return {"mode": "replay", "limits": limits, "candidates": results, "best": best,
            "scope": "仅覆盖提供的候选与逐拍样本。误差以输出码为单位。位宽之和不是综合资源或全局最优证明。"}
