<p align="center">
  <a href="README.md">中文</a>
  <span>&nbsp;|&nbsp;</span>
  <a href="README-EN.md"><strong>English</strong></a>
</p>

<p align="center">
  <img src="assets/readme/hero-overview.png" alt="Verilog Generator: from RTL intent to reviewable delivery" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="Apache-2.0 license" src="https://img.shields.io/badge/license-Apache--2.0-2ad4ee"></a>
  <img alt="VERSION v3.0.0" src="https://img.shields.io/badge/version-v3.0.0-8ce85d">
  <img alt="Verilog-2001" src="https://img.shields.io/badge/RTL-Verilog--2001-ffb85c">
  <img alt="Agent skill" src="https://img.shields.io/badge/target-agent%20skill-8ce85d">
</p>

<p align="center">
  <strong>Readable RTL → clear behavior → reviewable delivery</strong><br>
  Give AI the design intent, review the behavior preview, and receive artifacts you can inspect and verify.
</p>

Verilog Generator is an agent skill for practical Verilog-2001 work. It helps you create a module from a clear requirement, understand an existing RTL design, add semantic comments, repair a problem from real diagnostics, and run the checks that your task actually needs.

## Demo

Run `.\install.bat`, select `deepseek`, then enter this prompt in the `verilog` workspace in DeepSeek Harness.

```text
/readable-verilog-generator 进行IIS的verilog设计
```

The demo follows a 16-bit stereo I²S transmitter from frame timing and RTL generation through 498 cycles of verification to the specification and implementation manual.

![I²S transmitter design in DeepSeek Harness, from installation and timing waveforms to verified RTL and PDF delivery](assets/readme/i2s-harness-session.gif)

## What it does

- Turn a module requirement into readable, synthesizable Verilog-2001 RTL.
- Explain an existing module through its ports, clock/reset behavior, state, timing, and data flow.
- Add or improve semantic comments without silently changing RTL behavior.
- Repair an existing design against a compiler, linter, simulator, or tool log.
- Prepare a testbench scaffold or request real simulation results when the environment is available.

The skill keeps results honest: a static review, a simulation, a synthesis run, and a hardware result are reported separately. A check that did not run is never presented as a completed result.

| Skill | Use |
| --- | --- |
| [Orchestrator](skills/readable-verilog-generator/SKILL.md) | Coordinate the skills from specification through verification and delivery. |
| [Specification](skills/readable-verilog-spec/SKILL.md) | Define ports and cycle behavior with WaveDrom timing diagrams. |
| [Reference model](skills/readable-verilog-model/SKILL.md) | Generate expected outputs with an independent cycle-level Python model. |
| [RTL generation](skills/readable-verilog-generate/SKILL.md) | Write a Verilog-2001 module from the confirmed specification. |
| [RTL editing](skills/readable-verilog-edit/SKILL.md) | Modify, repair or annotate existing Verilog. |
| [Formatting](skills/readable-verilog-format/SKILL.md) | Preview and apply Verilog formatting changes. |
| [Static review](skills/readable-verilog-review/SKILL.md) | Check ports, drivers, combinational logic and handshakes. |
| [Verification](skills/readable-verilog-verify/SKILL.md) | Compile RTL and run a self-checking testbench. |
| [Debug](skills/readable-verilog-debug/SKILL.md) | Trace simulation mismatches and synthesis errors to the RTL. |
| [Bus interfaces](skills/readable-verilog-bus/SKILL.md) | Define ports, timing and transfer conditions for each protocol. |
| [FPGA resources](skills/readable-verilog-fpga/SKILL.md) | Select primitives or IP for the target device. |
| [Workspace](skills/readable-verilog-workspace/SKILL.md) | Set up project directories and organize source files. |
| [Manuals](skills/readable-verilog-manual/SKILL.md) | Publish the specification and implementation manual. |

## Install

For a complete design, the main skill coordinates specification discussion, WaveDrom diagrams, an independent Python model, golden traces, RTL implementation, format, review and simulation. Reopening a specification invalidates its approval. See the [dispatcher guide](skills/readable-verilog-generator/references/dispatch.md) and [signal contract with timing example](skills/readable-verilog-spec/references/contract.md). Complete specification review uses a local WaveDrom CLI to render SVG.

Each specialist carries its executable code under its own `scripts/` directory.

Clone main and run `.\install.bat` (Windows) or `bash install.sh` (Linux/macOS with Bash 4.2+) at the repository root. The root RELEASE_RECEIPT.json verifies the installable payload. Alternatively, extract verilog-suite-v3.0.0.zip from the [v3.0.0 Release](https://github.com/Eriemon/verilog-generator/releases/tag/v3.0.0) and use the same entry points. For development, configure the checkout environment with `python tools/setup_environment.py`.

Entrypoints: `readable-verilog-generator`, `readable-verilog-spec`, `readable-verilog-model`, `readable-verilog-generate`, `readable-verilog-edit`, `readable-verilog-format`, `readable-verilog-review`, `readable-verilog-verify`, `readable-verilog-debug`, `readable-verilog-workspace`, `readable-verilog-manual`, `readable-verilog-bus`, `readable-verilog-fpga`

Run `.\install.bat`, `.\install.ps1`, or `bash install.sh` in a terminal to choose one platform by number. For unattended runs and JSON output, specify the platform explicitly.

Installation tests Markdown headings and tables, and reports the detected Word or Writer backend. If ConvertFrom-Markdown is unavailable, the exporter tries the Markdig library bundled with PowerShell.

From the installed main skill, run `python -B scripts/check_environment.py` for a single report on the installation layout, Python dependencies, Icarus, WaveDrom and document export dependencies. Reuse the reported interpreter for subsequent commands.

DeepSeek Harness also supports a third-party bundle. Download the [DSH plugin TGZ](https://github.com/Eriemon/verilog-generator/releases/download/v3.0.0/dsh-readable-verilog-3.0.0.tgz) and run `dsh plugin --profile web add ./dsh-readable-verilog-3.0.0.tgz`. The bundle registers the same 13 skills and a runtime lookup tool. [Plugin installation and usage](docs/plugins/deepseek-harness/index.md)

Start an end-to-end design with `dispatch --work-dir <project> --goal "<deliverable and acceptance criteria>"`. Confirm the implementation target and comment language at intake (Chinese by default, English or a custom language). Body comments and region headings follow that choice; module headers keep English and Chinese. The dispatcher returns the stage plan and current owner, and resumes the recorded objective. The host agent synchronizes its native Goal when available. [Host Goal integration](skills/readable-verilog-generator/references/host-goal.md)

Installation checks pinned versions and imports in the main skill’s existing `.venv`. A healthy environment is reused. An incomplete one reports dependency errors and offers interactive repair; declining returns exit code 1. Creating a new environment is optional. To configure it later, run `python scripts/setup_environment.py --env-dir .venv` from the installed main skill. From subsequent RTL projects, invoke the same script by absolute path with `--check` to obtain the interpreter. Both the repository and the release keep the Windows x64 / CPython 3.11 dependencies in `assets/offline/windows-x64-cp311/wheelhouse/`. Build with `python tools/install_suite.py --package <new-directory>`. For offline deployment, extract the Release installation ZIP and run its root `install.bat` with a compatible Python and local Icarus.

```text
.\install.ps1 -Platform codex -DryRun -Json
.\install.ps1 -Platform codex -Json
```

```bash
bash install.sh --platform codex --dry-run --json
bash install.sh --platform codex --json
```

```bat
install.bat -Platform codex -DryRun -Json
install.bat -Platform codex -Json
```

Real wrapper writes automatically back up an existing target before replacement; `DryRun` never writes. Source checkouts verify the installable payload against the root receipt. Standalone bundles verify the entire package. See `docs/tools/install_suite.md` for the installation contract.

## Before you start

Prepare only the material that matches your task:

![What to prepare for a Verilog task](assets/readme/project-facts.png)

- **New module:** purpose, module name, ports, clock and reset semantics, cycle-by-cycle behavior, protocol rules, boundary cases, and the checks you expect.
- **Existing RTL review:** the `.v` files, relevant testbench or integration context, and the questions or risks you want reviewed.
- **Commenting or repair:** the original RTL, the diagnostic or log, the intended behavior, and whether the change must be comment-only or may change logic.
- **Simulation or external validation:** a usable testbench with expected outcomes, the simulator/tool environment, and any required project or remote access.

If something important is missing, the skill asks for it before making a consequential change.

## How to call it

Use a normal request. These examples are ready to adapt:

```text
Use $readable-verilog-generator to create a Verilog-2001 AXI-Stream packet counter.
First ask for any missing interface and timing details, then show me the module spec
and WaveDrom behavior preview before generating RTL.
```

```text
Use $readable-verilog-generator to review this RTL for reset behavior, handshake
errors, width issues, naming, comments, and synthesis risks. Do not modify the file.
```

```text
Use $readable-verilog-generator to add semantic comments to this Verilog file.
Preserve every RTL token and show the comment-only verification result.
```

```text
Use $readable-verilog-generator to diagnose and repair this module from the
attached simulator log. Show the proposed change and validation results first.
```

## Preview and confirm before generation

For a new module or a behavior-changing repair, ask for a preview before asking AI to write the final RTL. The preview should make these decisions visible:

![Preview and confirmation before generation](assets/readme/design-profile.png)

1. Interface, port directions, widths, clock, and reset behavior.
2. State transitions, handshake conditions, data-path timing, and corner cases.
3. At least one WaveDrom scenario that shows the intended cycle behavior.
4. The checks that will be run and what each result can prove.

Confirm the preview only after the behavior matches your intent. If it does not, revise the requirement and preview again; do not treat an unconfirmed interpretation as the final design.

## What you receive

Depending on the request, the handoff can include:

![What you receive after the task](assets/readme/rule-rendering.png)

- readable Verilog-2001 source (`.v`);
- the published specification (`spec/spec.md`);
- WaveDrom behavior files (`.json` and rendered `.svg`);
- a testbench scaffold or updated testbench when requested;
- review, repair, static-check, simulation, or tool reports showing only checks that actually ran;
- a concise explanation of remaining assumptions, warnings, and unverified areas.

## Review and deliver

![Reviewable delivery](assets/readme/evidence-guard.png)

Review the generated files and the checks that actually ran before accepting the handoff. Keep assumptions and unverified areas visible.

## Example result

The example below is a 32-bit AXI-Stream meter. It counts bytes only after a `TVALID`/`TREADY` transfer, counts packets on a transferred `TLAST`, and saturates instead of wrapping.

```verilog
// AXI-Stream transaction detection
assign flag_transfer = i_axis_tvalid & i_axis_tready;
assign flag_packet_end = flag_transfer & i_axis_tlast;

always@(posedge i_axis_aclk or negedge i_axis_arstn)begin
	if(i_axis_arstn == 1'b0)begin
		cnt_packet_o <= 32'd0;
	end else if(i_clear == 1'b1)begin
		cnt_packet_o <= 32'd0;
	end else if(flag_packet_end == 1'b1)begin
		if(data_frame_sum[32] == 1'b0)begin
			cnt_packet_o <= data_frame_sum[31:0];
		end else begin
			cnt_packet_o <= 32'hFFFF_FFFF;
		end
	end
end
```

**[Open the complete commented source →](assets/examples/readme/axis_packet_meter.v)**

| Example check | Result |
| --- | ---: |
| Formatter AST | `PASS` |
| Readability, comments, naming, profile | `PASS` |
| Errors | `0` |
| Strict warnings | `0` |

> This is an example static result for the published sample. It does not claim that a simulator, synthesis tool, hardware target, or remote environment ran.

## Star History

<a href="https://www.star-history.com/?repos=Eriemon/verilog-generator&amp;type=date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=Eriemon/verilog-generator&amp;type=date&amp;theme=dark">
    <img alt="GitHub stars for Eriemon/verilog-generator over time" src="https://api.star-history.com/chart?repos=Eriemon/verilog-generator&amp;type=date">
  </picture>
</a>

## Authors and citation

Jiyuan Liu and He Li · Southeast University（东南大学）· HIQC (Heterogeneous Intelligence and Quantum Computing Laboratory)

If this skill supports your research, teaching, or engineering work, cite [CITATION.cff](CITATION.cff).

```bibtex
@software{liu_2026_verilog_generator,
  author       = {Jiyuan Liu and He Li},
  title        = {{Verilog Generator}: An Agent Skill for Verilog-2001 RTL Workflows},
  year         = {2026},
  version      = {3.0.0},
  url          = {https://github.com/Eriemon/verilog-generator},
  license      = {Apache-2.0},
  note         = {Agent skill for readable Verilog-2001 RTL workflows}
}
```

---

<p align="center">
  <a href="skills/readable-verilog-generator/SKILL.md">Skill details</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="LICENSE">Apache License 2.0 (Apache-2.0)</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="CITATION.cff">Citation</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="mailto:erie@seu.edu.cn">Contact</a>
</p>
