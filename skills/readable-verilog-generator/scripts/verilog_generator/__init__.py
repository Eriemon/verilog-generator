"""Resolve the suite CLI against implementations shipped by its sibling skills."""
from pathlib import Path


_owner = Path(__file__).resolve().parents[2]
if (_owner / "SKILL.md").is_file():
    for _task in ("workspace", "spec", "model", "precision", "rtl-implement", "edit", "format", "review", "verify", "debug", "manual", "bus", "fpga", "schematic"):
        __path__.append(str(_owner.parent / f"readable-verilog-{_task}" / "scripts"))
