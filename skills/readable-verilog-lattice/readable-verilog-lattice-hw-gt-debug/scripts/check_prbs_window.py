"""Evaluate two cumulative PRBS counter samples from one declared uninterrupted lane test."""
import argparse
import json
import math
from pathlib import Path


def evaluate(window, limit):
    if not math.isfinite(limit) or not 0 < limit <= 1:
        raise ValueError("BER limit must be in (0, 1]")
    first, last = window["start"], window["end"]
    for key in ("lane","pattern","loopback","counter_epoch"):
        if not isinstance(first[key], str) or not first[key] or first[key] != last[key]:
            raise ValueError(f"unknown or changed {key}")
    for row in (first, last):
        rate = row["rate_gbps"]
        if type(rate) not in (int, float) or not math.isfinite(rate) or rate <= 0 or rate != first["rate_gbps"]:
            raise ValueError("invalid or changed lane rate")
        if row["locked"] is not True:
            raise ValueError("PRBS checker not locked")
        for key in ("checked_bits","errors","lock_losses"):
            if type(row[key]) is not int or row[key] < 0:
                raise ValueError(f"invalid counter: {key}")
    bits = last["checked_bits"] - first["checked_bits"]
    errors = last["errors"] - first["errors"]
    if last["lock_losses"] != first["lock_losses"] or bits <= 0 or errors < 0 or errors > bits:
        raise ValueError("invalid delta, lost lock, reset or wrap; start a new window")
    result = {"lane": first["lane"], "checked_bits": bits, "errors": errors, "observed_ber": errors / bits}
    if errors:
        result["status"] = "observed_above_limit" if errors / bits > limit else "observed_within_limit"
    else:
        upper = -math.expm1(math.log(0.05) / bits)
        result.update(zero_error_upper_95=upper,
                      status="zero_error_bound_met" if upper <= limit else "insufficient_bits")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("window", type=Path)
    cli.add_argument("--limit", type=float, required=True)
    args = cli.parse_args()
    try:
        result = evaluate(json.loads(args.window.read_bytes()), args.limit)
    except (OSError, ValueError, TypeError, KeyError) as error:
        result = {"status": "incomplete", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] not in ("zero_error_bound_met", "observed_within_limit"))
