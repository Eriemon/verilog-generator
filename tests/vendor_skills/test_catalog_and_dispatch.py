"""Exercise general IP and rebuild contracts without representing test doubles as vendor runs."""
import argparse
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch


SKILLS = Path(__file__).resolve().parents[2] / "skills"


def script(vendor, task, filename):
    group = "readable-verilog-" + vendor
    return SKILLS / group / (group + "-" + task) / "scripts" / filename


class CatalogAndDispatch(unittest.TestCase):
    def test_pds_discovers_parameters_and_rejects_invalid_requests_before_generation(self):
        tool = script("pds", "ip-configurator", "generate_from_catalog.py")
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "index.xml").write_text(
                "<ip_index><header><name>Arithmetic</name><vendor>lab</vendor><version>1</version></header>"
                '<supported><family name="Logic"/></supported><param_list><param><name>WIDTH</name>'
                "<type>int</type><default>8</default><min>2</min><max>32</max></param></param_list></ip_index>")
            base = [sys.executable, "-B", str(tool), "--model", str(work)]
            probe = subprocess.run([*base, "--describe"], capture_output=True, timeout=10)
            self.assertEqual(probe.returncode, 0, probe.stderr)
            self.assertEqual(json.loads(probe.stdout)["parameters"]["WIDTH"]["max"], "32")
            for setting, reason in (("WIDTH=1", "min=2"), ("UNKNOWN=8", "unknown parameters")):
                failed = subprocess.run([*base, "--instance", "arithmetic", "--family", "Logic", "--device", "chip",
                                         "--package", "pkg", "--speedgrade=-1", "--output", str(work / "out"),
                                         "--set", setting], capture_output=True, timeout=10)
                self.assertNotEqual(failed.returncode, 0)
                self.assertIn(reason, json.loads(failed.stdout)["reason"])
                self.assertFalse((work / "out").exists())

    def test_td_replay_flags_and_external_inputs(self):
        check = runpy.run_path(str(script("td", "revision-control", "check_replay_inputs.py")))["inventory"]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            proj = root / "design"
            proj.mkdir()
            (root / "logic.v").touch()
            path = proj / "top.al"
            path.write_text('<Project><Source_Files><Verilog><File>../logic.v</File>'
                            '<File Path="optional.v"><FileInfo><Attr Name="UsedInSyn" Val="false"/>'
                            '</FileInfo></File></Verilog></Source_Files></Project>')
            self.assertEqual(check(path, root, "syn")["issues"], [])
            self.assertEqual(check(path, proj, "syn")["issues"], ["outside handoff root: ../logic.v"])
            self.assertEqual(check(path, root, "pnr")["issues"], ["missing: optional.v"])

    @unittest.skipUnless(shutil.which("tclsh"), "Tcl interpreter required")
    def test_native_tcl_checks_before_writing(self):
        gowin = script("gowin", "ip-configurator", "configure_instance.tcl").as_posix()
        libero = script("libero", "ip-configurator", "generate_catalog_core.tcl").as_posix()
        trial = """
set calls {}
proc get_ips {name} {return [list $name]}
proc list_property {obj} {return {WIDTH LATENCY}}
proc report_property {obj} {}
proc set_property {key value obj} {lappend ::calls [list set $key $value]}
proc generate_target {obj} {lappend ::calls generate}
proc create_and_configure_core {args} {lappend ::calls create}
proc generate_component {args} {lappend ::calls generate}
if {![catch {configure_instance block [dict create WIDTH 9 ABSENT 1]}]} {exit 2}
if {[llength $calls]} {exit 3}
configure_instance block [dict create WIDTH 9 LATENCY 2]
if {$calls ne {{set WIDTH 9} {set LATENCY 2} generate}} {exit 4}
set calls {}
if {![catch {generate_catalog_core v:l:n:r new_block {bad}}]} {exit 5}
if {[llength $calls]} {exit 6}
generate_catalog_core v:l:n:r new_block {WIDTH:12}
if {$calls ne {create generate}} {exit 7}
puts CONTROL_PASS
"""
        with tempfile.TemporaryDirectory() as temp:
            test = Path(temp) / "control.tcl"
            test.write_text(f"source {{{gowin}}}\nsource {{{libero}}}\n" + trial, encoding="utf8")
            result = subprocess.run(["tclsh", str(test)], cwd=temp, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(b"CONTROL_PASS", result.stdout)

    def test_efinity_requires_validated_parameters_and_a_new_wrapper(self):
        run = runpy.run_path(str(script("efinity", "ip-configurator", "generate_catalog_ip.py")))["generate"]
        api = Mock()
        native = Mock()
        native.IPMDesignAPI.return_value = api
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp).resolve()
            params = work / "options.json"
            params.write_text('{"WIDTH": "9"}')
            args = argparse.Namespace(family="F", device="D", vendor="V", library="L", core="C", module="unit",
                                      parameters=params, output=work / "invalid", wrapper="unit.wrapper")
            with patch.dict(sys.modules, {"ipm_api_service.design": native, "common.logger": Mock()}):
                api.validate_ip.return_value = (False, ["incompatible"], [])
                with self.assertRaisesRegex(ValueError, "validation failed"):
                    run(args)
                api.generate_ip.assert_not_called()
                api.validate_ip.return_value = (True, [], [])
                api.generate_ip.return_value = "done"
                args.output = work / "missing"
                with self.assertRaisesRegex(ValueError, "missing or empty"):
                    run(args)
                def partial_output(**_):
                    Path(args.wrapper).write_bytes(b"partial output")
                    return "ERROR: failed"
                api.generate_ip.side_effect = partial_output
                args.output = work / "partial"
                with self.assertRaisesRegex(ValueError, "native generation failed"):
                    run(args)
                def complete_output(**_):
                    Path(args.wrapper).write_bytes(b"test double output")
                    return "done"
                api.generate_ip.side_effect = complete_output
                args.output = work / "complete"
                self.assertTrue(run(args)["parameters_validated"])
                with self.assertRaises(FileExistsError):
                    run(args)
