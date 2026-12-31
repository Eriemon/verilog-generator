"""Cycle model for the four-lane unsigned absolute-difference sum."""
import json
import sys
from collections import deque


def sad(a, b):
    """Use unbounded arithmetic, independent of the RTL adder tree."""
    return sum(abs(x - y) for x, y in zip(a.to_bytes(4, "little"), b.to_bytes(4, "little")))


def simulate(inputs):
    # A sample accepted on edge n appears after edge n+2. None is a bubble, not a zero SAD.
    pending = deque([None, None])
    held = 0
    trace = []
    for row in inputs:
        if row["i_rst"]:
            pending = deque([None, None])
            held = 0
            result = None
        else:
            pending.append(sad(row["i_a"], row["i_b"]) if row["i_valid"] else None)
            result = pending.popleft()
            if result is not None:
                held = result
        trace.append({"o_valid": int(result is not None), "o_sad": held})
    return trace


if __name__ == "__main__":
    json.dump(simulate(json.load(sys.stdin)["case"]["inputs"]), sys.stdout)
