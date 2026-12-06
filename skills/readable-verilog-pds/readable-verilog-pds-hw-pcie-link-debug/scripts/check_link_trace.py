"""Qualify an observed PCIe training window, retaining first full link and later regressions."""
import argparse
import csv
import json
import math
from pathlib import Path


def check(path, rate, lanes, count):
    if not math.isfinite(rate) or rate <= 0 or lanes <= 0 or count < 2:
        raise ValueError("specify positive negotiated targets and at least two consecutive samples")
    first_full = last_time = None
    streak = losses = samples = 0
    states = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            time = float(row["time_us"])
            observed_rate, width = float(row["rate_gt_s"]), int(row["lanes"])
            up = row["link_up"]
            state = row["state"].strip()
            if (not math.isfinite(time) or (last_time is not None and time <= last_time)
                    or not state or up not in ("0","1") or not math.isfinite(observed_rate) or observed_rate < 0 or width < 0):
                raise ValueError("unknown field or unordered samples")
            last_time = time
            samples += 1
            if not states or states[-1] != state:
                states.append(state)
            full = state == "L0" and up == "1" and observed_rate >= rate and width >= lanes
            if full:
                streak += 1
                if first_full is None:
                    first_full = time
            else:
                if streak:
                    losses += 1
                streak = 0
    return {"status": "target_window_met" if streak >= count and not losses else "target_not_demonstrated",
            "states": states, "first_full_us": first_full, "later_regressions": losses,
            "final_consecutive_samples": streak, "samples": samples}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("trace", type=Path)
    cli.add_argument("--rate", type=float, required=True, help="minimum negotiated GT/s per lane")
    cli.add_argument("--lanes", type=int, required=True)
    cli.add_argument("--samples", type=int, default=2)
    args = cli.parse_args()
    try:
        result = check(args.trace, args.rate, args.lanes, args.samples)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error) as error:
        result = {"status": "incomplete", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "target_window_met")
