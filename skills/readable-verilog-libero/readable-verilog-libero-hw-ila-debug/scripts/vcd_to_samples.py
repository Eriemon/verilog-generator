"""Reconstruct sampled CSV rows from a digital VCD capture with an explicit sampling clock."""
import argparse
import csv
from pathlib import Path
import sys


def samples(path, clock, requested):
    with path.open(encoding="utf-8-sig") as stream:
        tokens = (token for line in stream for token in line.split())
        scopes, names = [], {}
        for token in tokens:
            if not token.startswith("$"):
                raise ValueError("invalid declaration")
            fields = []
            for item in tokens:
                if item == "$end":
                    break
                fields.append(item)
            else:
                raise ValueError("truncated declaration")
            if token == "$scope":
                scopes.append(fields[1])
            elif token == "$upscope":
                scopes.pop()
            elif token == "$var":
                fullname = ".".join([*scopes, fields[3]])
                # Preserve separate single-bit declarations such as bus [0].
                if len(fields) > 4 and ":" not in fields[4]:
                    fullname += fields[4]
                if fullname in names:
                    raise ValueError(f"ambiguous declaration: {fullname}")
                names[fullname] = (fields[2], int(fields[1]), fields[0])
            elif token == "$enddefinitions":
                break
        else:
            raise ValueError("missing enddefinitions")
        selected = [names[name] for name in [clock, *requested]]
        clock_id, width, _ = selected[0]
        if width != 1:
            raise ValueError("clock must be one bit")
        widths = {code: width for code, width, _ in selected}
        values = dict.fromkeys(widths, "x")
        time = -1
        rising = False
        switched = False
        rows = []
        for token in tokens:
            if token.startswith("#"):
                stamp = int(token[1:])
                if stamp < 0 or stamp < time:
                    raise ValueError("invalid timestamp ordering")
                if stamp != time:
                    if rising:
                        rows.append([len(rows), time, *(values[c] for c, _, _ in selected[1:])])
                    rising, switched = False, False
                time = stamp
            elif token in ("$end","$dumpvars","$dumpall","$dumpon","$dumpoff"):
                continue
            elif token == "$comment":
                for comment in tokens:
                    if comment == "$end":
                        break
            else:
                kind = token[0].lower()
                if kind in "01xz":
                    bits, code = kind, token[1:]
                elif kind in ("b","r","s"):
                    bits, code = token[1:].lower(), next(tokens)
                else:
                    raise ValueError(f"unsupported VCD record: {token[:35]}")
                if code not in widths:
                    continue
                if not bits or kind in ("r","s") or any(bit not in "01xz" for bit in bits):
                    raise ValueError("selected probe must be digital")
                value = bits if "x" in bits or "z" in bits else str(int(bits, 2))
                if code == clock_id and value != values[code]:
                    if switched:
                        raise ValueError("multiple clock transitions at one timestamp")
                    rising = values[code] == "0" and value == "1"
                    switched = True
                values[code] = value
        if rising:
            rows.append([len(rows), time, *(values[c] for c, _, _ in selected[1:])])
        if not rows:
            raise ValueError("no observed 0-to-1 sampling edge")
        return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("vcd", type=Path)
    cli.add_argument("--clock", required=True, help="exact hierarchical one-bit signal")
    cli.add_argument("--probe", action="append", required=True, help="CSV_column=hierarchical.signal")
    cli.add_argument("--output", type=Path, required=True, help="new CSV file")
    args = cli.parse_args()
    try:
        probes = {}
        for spec in args.probe:
            label, sep, signal = spec.partition("=")
            if not sep or not label or not signal or label in probes or label in ("sample","vcd_tick"):
                raise ValueError(f"invalid or duplicate probe: {spec}")
            probes[label] = signal
        rows = samples(args.vcd, args.clock, list(probes.values()))
        with args.output.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["sample","vcd_tick",*probes])
            writer.writerows(rows)
    except (OSError, ValueError, KeyError, IndexError, StopIteration, csv.Error) as error:
        cli.exit(1, f"> ERR: [VCD] {error}\n")
    print(f"> INFO: [VCD] {len(rows)} rising-edge samples written to {args.output}")
