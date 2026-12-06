"""Decode the documented Logos2 HMIC_S training fields from captured raw debug ports."""
import argparse
import json


def word(text):
    value = int(text, 0)
    if not 0 <= value < 2**32:
        raise argparse.ArgumentTypeError("expected an unsigned 32-bit port value")
    return value


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--debug-data", type=word, required=True)
    cli.add_argument("--debug-calib-ctrl", type=word, required=True)
    args = cli.parse_args()
    data, control = args.debug_data, args.debug_calib_ctrl
    error = bool(control & 1)
    print(json.dumps({"coarse_slip_step": data & 15, "read_clk_ctrl": (data >> 4) & 7,
                      "gate_win_size": (data >> 7) & 15, "gate_check_pass_raw": (data >> 11) & 1,
                      "dbg_main": (control >> 26) & 15, "calib_error": error}))
    raise SystemExit(error)
