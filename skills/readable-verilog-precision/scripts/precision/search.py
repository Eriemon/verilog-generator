"""Search fixed-point grids with exact arithmetic, independent of model execution."""
from fractions import Fraction


def number(value):
    if type(value) not in (int, float, str):
        raise ValueError("范围、样本和误差限必须为数值")
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError("数值须为有限整数、小数或分数") from exc


def active_sample(row, pin, guard, checked):
    """Mask only known inactive beats. Explicit specification checks always apply."""
    if not guard:
        return True
    flag = row["outputs"][guard["port"]]
    if type(flag) is not int or flag not in (0, 1):
        raise ValueError(f"{pin} 的参考有效位必须为已知的 0 或 1")
    return flag == guard["equals"] or (row["case"], row["cycle"], pin) in checked


def signal_search(signal, trace, *, ports=None, checked=()):
    """Find the smallest non-overflowing format for each permitted fractional width."""
    width, frac, signed = signal["width"], signal["fraction"], signal["signed"]
    if (type(signed) is not bool or type(width) is not int or type(frac) is not int
            or not 1 <= width <= 1024 or not 0 <= frac <= width - int(signed)):
        raise ValueError("需要布尔 signed、1..1024 位 width 和合法的非负小数位数 fraction")
    low, high, limit = (number(signal[k]) for k in ("min", "max", "max_abs_error"))
    scale = 1 << frac
    a, b = low * scale, high * scale
    bound = 1 << (width - int(signed))
    if (low > high or limit < 0 or a.denominator != 1 or b.denominator != 1
            or a < (-bound if signed else 0) or b >= bound):
        raise ValueError("上下界须为原格式可表示的有序端点，误差限须非负")
    if ("samples" in signal) == ("output" in signal):
        raise ValueError("选择一个 golden 输出或提供模型内部采样值")
    if "output" in signal:
        pin = signal["output"]
        if ports is not None and (pin not in ports or ports[pin].get("kind") != "data"
                                  or any(p.get("valid_when", {}).get("port") == pin for p in ports.values())):
            raise ValueError(f"{pin} 不是数据输出，控制与握手信号必须保持精确")
        guard = ports[pin].get("valid_when") if ports else None
        encoding = signal.get("encoding", "integer")
        if encoding not in ("integer", "bits"):
            raise ValueError("encoding 仅支持 integer 或 bits")
        samples = []
        for row in trace:
            if not active_sample(row, pin, guard, checked):
                continue
            code = row["outputs"][pin]
            if encoding == "bits":
                if isinstance(code, str) and len(code) == width and not set(code) - {"0", "1"}:
                    code = int(code, 2)
                if type(code) is not int or not 0 <= code < 1 << width:
                    raise ValueError(f"{pin} 位模式必须是原宽度的无符号整数或二进制串")
                if signed and code >= bound:
                    code -= 1 << width
            if type(code) is not int:
                raise ValueError(f"{pin} 有效样本必须是整数码，不能把未知值当作零")
            samples.append(Fraction(code, scale))
    else:
        if not isinstance(signal["samples"], list):
            raise ValueError("samples 应为数组")
        samples = list(map(number, signal["samples"]))
    if not samples or any(x < low or x > high or (x * scale).denominator != 1 for x in samples):
        raise ValueError("模型样本为空、超出声明范围或不在原定点网格上")
    # Convert once. Distance to the nearest grid point is independent of tie direction.
    codes = {int(x * scale) for x in samples}
    candidates = []
    for f in range(frac + 1):
        unit = 1 << f
        left, right = round(low * unit), round(high * unit)
        # Monotone rounding bounds all codes by the two rounded endpoints.
        if signed:
            bits = 1 + max(max(0, -left - 1).bit_length(), max(0, right).bit_length(), f)
        else:
            bits = max(1, right.bit_length(), f)
        # The largest grid error is at a half step, or at one of the endpoints.
        stride = 1 << (frac - f)
        midpoint = int(a) + (stride // 2 - int(a)) % stride
        error = max(abs(low - Fraction(left, unit)), abs(high - Fraction(right, unit)))
        if stride > 1 and midpoint <= b:
            error = Fraction(1, 2 * unit)
        residuals = (code % stride for code in codes)
        measured = Fraction(max(min(r, stride - r) for r in residuals), scale)
        candidates.append({"width": bits, "fraction": f, "range_max_abs_error": str(error),
                           "sample_max_abs_error": str(measured), "feasible": bits <= width and error <= limit})
    best = min((row for row in candidates if row["feasible"]),
               key=lambda row: (row["width"], Fraction(row["range_max_abs_error"]), -row["fraction"]))
    return {"name": signal["name"], "signed": signed, "baseline_width": width, "baseline_fraction": frac,
            "range": [str(low), str(high)], "max_abs_error": str(limit), "sample_count": len(samples),
            "candidates": candidates, "best": best, "bits_saved": width - best["width"],
            "requires_rounding": best["range_max_abs_error"] != "0"}


def search(config, golden, *, ports=None, checked=()):
    if "candidates" in config:
        if "signals" in config or ports is None:
            raise ValueError("模型回放需要已确认的输出契约，不能混用 signals")
        from .replay import evaluate
        return evaluate(config, golden["trace"], ports, checked)
    signals = config["signals"]
    if not isinstance(signals, list) or not signals:
        raise ValueError("signals 需要至少一个待分析信号")
    results = []
    names = set()
    for signal in signals:
        name = signal.get("name") if isinstance(signal, dict) else None
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("信号名须为非空且不重复的字符串")
        names.add(name)
        results.append(signal_search(signal, golden["trace"], ports=ports, checked=checked))
    total = sum(row["baseline_width"] for row in results)
    saved = sum(row["bits_saved"] for row in results)
    return {"rounding": "nearest_ties_to_even", "signals": results,
            "storage_bits": {"baseline": total, "candidate": total - saved, "saved": saved},
            "scope": "逐信号定点网格，每路按一个寄存字估算。未证明联合输出误差，未综合，未修改规格或 golden。"}
