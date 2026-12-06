"""Build the PGL100H synchronous 32-bit, 512-word FIFO from the installed IP model."""
import argparse
import json
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

from generate_from_catalog import generate


def create(args):
    model = args.pds_root.resolve() / "ip/module_ip/ipml_flex_ram/ipml_flex_ram_eval/ipml_fifo"
    # Both the FIFO mode and the clock-mode parameter must match this example's testbench.
    selected = {"FIFO_TYPE": "SYN_FIFO", "ASYN_FIFO_EN": "false", "SAMEWIDTH_EN": "true",
                "WR_DATA_WIDTH": "32", "RD_DATA_WIDTH": "32", "WR_DEPTH_WIDTH": "9",
                "RD_DEPTH_WIDTH": "9", "ALMOST_FULL_NUM": "508", "ALMOST_EMPTY_NUM": "4",
                "RESET_TYPE": "SYNC", "OUTPUT_REG": "false"}
    target = {"family": "Logos", "device": "PGL100H", "package": "FBG900", "speedgrade": "-6"}
    generator = args.pds_root.resolve() / "bin/ip_generate.exe"
    return generate(model, args.output.resolve(), generator, target, "sample_fifo", selected,
                    expected_model="Logos DRM Based FIFO")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pds-root", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    try:
        result = create(cli.parse_args())
    except (OSError, ValueError, ET.ParseError, subprocess.TimeoutExpired) as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "generated")
