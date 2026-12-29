# Contributing

Thank you for improving Verilog Generator. This repository is an agent skill first: changes should help an AI coding agent produce, inspect, repair, and validate Verilog RTL with stronger discipline.

## Contribution Principles

- Keep `SKILL.md` concise and operational.
- Move detailed background, tool behavior, schemas, and long examples into `references/`.
- Keep each workflow in its owning skill under `skills/readable-verilog-*/scripts/`. The shared CLI starts at `skills/readable-verilog-generator/scripts/verilog_generator/__main__.py`.
- Generate only synthesizable Verilog-2001 RTL and governed verification-side artifacts.
- Do not claim Vivado/xsim, VCS, iverilog, or yosys validation passed unless those tools actually ran.
- Keep generated outputs, temporary reports, local credentials, session traces, and machine-specific paths out of commits.

## Suggested Workflow

1. Open an issue describing the agent behavior, interface pattern, validation problem, or documentation improvement.
2. Make a focused change with a clear before/after behavior.
3. Run the relevant static validation and package checks.
4. Include command output or validation evidence in the pull request.

## Validation

Each skill starts at `metadata.version: "v1.0.0"` in its own `SKILL.md`. Each subsequent Git commit that changes its Markdown body increments its version once, independently of the suite release. Both patch and minor digits roll over at ten: the tenth change gives `v1.1.0` and the hundredth gives `v2.0.0`. After committing body edits, run `python tools/install_suite.py --write-source-receipt` in the full checkout and include the refreshed metadata and receipt in the release. Use `python tools/skill_versions.py --check` to check the versions without writing files. See [the counting rules](docs/tools/skill_versions.md).

Use the suite’s configured Python environment from the checkout root. The following checks leave RTL unchanged.

```powershell
python -B -m verilog_generator --help
python -B -m verilog_generator review --check-only .\assets\examples\readme\axis_packet_meter.v
python -B .\skills\readable-verilog-generator\scripts\check_environment.py --env-dir .venv
python -B -X utf8 -m unittest discover -s tests/workflows
python -B tools/skill_versions.py --check
```

External HDL tooling is optional for many changes, but required before claiming simulator or implementation-tool acceptance.

## Documentation Expectations

- Keep the default `README.md` in Chinese and the English edition in `README-EN.md`.
- Keep examples short, reproducible, and aligned with the skill's Verilog-only scope.
