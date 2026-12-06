"""Generate a new Efinity IP instance in an empty output directory using the vendor API."""
import argparse
import json
from pathlib import Path
import os
import re
import sys


def generate(args):
    from ipm_api_service.design import IPMDesignAPI
    from common.logger import Logger

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.module):
        raise ValueError("invalid Verilog instance name")
    wrapper = Path(args.wrapper)
    if wrapper.is_absolute() or ".." in wrapper.parts or not wrapper.parts:
        raise ValueError("wrapper must be relative to the new output directory")
    config = json.loads(args.parameters.read_bytes())
    if not isinstance(config, dict) or not all(isinstance(k, str) and k for k in config):
        raise ValueError("parameters must be a JSON object with exact catalog keys")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    previous = Path.cwd()
    try:
        os.chdir(out)
        Logger.setup_logger(log_path_str=out)
        api = IPMDesignAPI(device_name=args.device, family_name=args.family, is_verbose=False)
        core = api.create_ip(module_name=args.module, vendor=args.vendor, library=args.library, name=args.core)
        if config:
            api.config_ip(module_name=args.module, configs=config)
        validated = api.validate_ip(module_name=args.module)
        if not validated[0]:
            raise ValueError(f"native parameter validation failed: {validated[1:]}")
        message = api.generate_ip(module_name=args.module)
        if message is False or re.search(r"(?im)^\s*(?:error\b|fatal\b|failed\b)|\bgeneration failed\b", str(message)):
            raise ValueError(f"native generation failed: {message}")
        target = out / wrapper
        if not target.is_file() or target.stat().st_size == 0:
            raise ValueError(f"generator returned {message!s}; missing or empty {wrapper}")
        return {"parameters_validated": True, "core": str(core), "generator_result": str(message),
                "new_wrapper": wrapper.as_posix()}
    finally:
        os.chdir(previous)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("family", "device", "vendor", "library", "core", "module", "wrapper"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--parameters", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new generation directory")
    try:
        result = generate(parser.parse_args())
    except (ImportError, OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError) as error:
        parser.exit(1, f"> ERR: [IP Manager] {error}\n")
    print(json.dumps(result))
