<p align="center">
  <a href="README.md">Chinese</a>
  <span>&nbsp;|&nbsp;</span>
  <a href="README-EN.md"><strong>English</strong></a>
</p>

<p align="center">
  <img src="assets/readme/hero-overview.png" alt="Verilog Generator: from RTL intent to reviewable delivery" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="Apache-2.0 license" src="https://img.shields.io/badge/license-Apache--2.0-2ad4ee"></a>
  <img alt="VERSION v3.8.0" src="https://img.shields.io/badge/version-v3.8.0-8ce85d">
  <img alt="Pre-release" src="https://img.shields.io/badge/Pre--release-4374cb">
  <img alt="Verilog-2001" src="https://img.shields.io/badge/RTL-Verilog--2001-ffb85c">
  <img alt="Agent skill" src="https://img.shields.io/badge/target-agent%20skill-8ce85d">
</p>

<p align="center">
  <strong>Readable RTL → clear behavior → reviewable delivery</strong><br>
  Give AI the design intent, review the behavior preview, and receive artifacts you can inspect and verify.
</p>

Verilog Generator is an agent skill for practical Verilog-2001 work. It helps you create a module from a clear requirement, understand an existing RTL design, add semantic comments, repair a problem from real diagnostics, and run the checks that your task actually needs.

## Roadmap

<table>
  <thead>
    <tr>
      <th width="185">Feature</th>
      <th>Highlights</th>
      <th width="227">Development status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center"><strong>Schematic&nbsp;design</strong></td>
      <td>The Human–AI Schematic Workbench is included in the v3.8.0 pre-release. The DeepSeek Harness integration plugin is still in testing. Happy New Year, and best wishes for 2027!</td>
      <td align="center">In&nbsp;internal&nbsp;testing<br>Expected&nbsp;January&nbsp;2027</td>
    </tr>
    <tr>
      <td align="center"><strong>Self-improving&nbsp;skills</strong></td>
      <td>The agent will analyze how each user works and refine skills to match their needs over time. A local database will record each change.</td>
      <td align="center">In&nbsp;internal&nbsp;testing<br>Expected&nbsp;January&nbsp;2027</td>
    </tr>
    <tr>
      <td align="center"><strong>Board&nbsp;support</strong></td>
      <td>Board support packages will cover widely used boards first. The agent will generate XDC, SDC and other constraint files for the selected board.</td>
      <td align="center">In&nbsp;internal&nbsp;testing<br>Expected&nbsp;February&nbsp;2027</td>
    </tr>
    <tr>
      <td align="center"><strong>Architecture&nbsp;design</strong></td>
      <td>A new architect workflow will draw on a design knowledge base before the Spec stage. Users can sketch an architecture diagram by hand or have AI generate one from a prompt to guide multiple specifications and RTL modules.</td>
      <td align="center">In&nbsp;internal&nbsp;testing<br>Expected&nbsp;March&nbsp;2027</td>
    </tr>
    <tr>
      <td align="center"><strong>Timing&nbsp;optimization</strong></td>
      <td>The agent will use timing reports to identify paths that miss timing requirements and make targeted design adjustments to help close timing.</td>
      <td align="center">In&nbsp;internal&nbsp;testing<br>Expected&nbsp;April&nbsp;2027</td>
    </tr>
  </tbody>
</table>

## History

| Version | Highlights |
| :---: | --- |
| &#8199;&#8199;&#8199;**v3.8.0**&#8199;&#8199;&#8199;<br>Pre-release | The new [Human–AI Schematic Workbench](skills/readable-verilog-schematic/SKILL.md) tracks task progress and module connections, preserving manual adjustments during automatic layout. You can save parameter changes to RTL, rename signals, edit logic blocks or entire RTL files, and configure resets for the project or individual modules. Review diffs, read the agent’s reasoning and suggestions, and reply. Fixes include unwanted line breaks in short assignments and missing port comments in module instances. Generated PDF manuals can now use existing reports to document the testbench, simulation results, coverage, resource usage after synthesis and implementation, timing and Fmax. |
| **v3.7.0** | New precision analysis and quantization search compare candidate bit widths and errors before RTL implementation. The Spec now covers calculations, pipeline pseudocode and architecture diagrams. The Manual explains how to integrate, implement and verify the design. Both PDFs improve navigation, figures, tables, equations and citations. |
| **v3.7.0**<br>Pre-release | At users’ request, this release adds independently installable EDA skills for FPGA tools from Anlogic, Gowin, eHiway, Efinix, Pango, Hercules Microelectronics, Lattice and Microchip, covering project creation, IP configuration, simulation, timing and board-level debug. The agent can also invoke AMD/Xilinx Ross AI and Altera QuartusIQ skills on demand. Users can ask the agent to install the skills they need from the official AMD/Xilinx repository or the official Altera skills package. |
| **v3.6.0** | At users’ request, this release adds dedicated skills for Verilog `generate` blocks, `function`, and `task`, improves Linux support, and streamlines the Codex workflow for faster execution. |
| **v3.4.0** | **FPGA vendors (10)** — AMD/Xilinx, Altera, Pango Micro, Anlogic, Gowin, Hercules Microelectronics, Efinix, Ehiway, Lattice, and Microchip/Microsemi. Expanded FPGA design support for these vendors. The skill guides selection of **vendor-specific primitives** by device family, such as `DSP48E1` for AMD/Xilinx 7 Series and `MULT18X18` for Gowin GW2A, and helps check **pin and timing constraints** for the target interface. |
| **v3.3.0** | Published the **DeepSeek Harness** plugin on npm. To install this release, search for `dsh-readable-verilog@3.3.0` or run `dsh plugin --profile web add dsh-readable-verilog@3.3.0`. |
| **v3.2.0** | Added distinct workflows for new designs, RTL debugging, and optimization. The new-design workflow checks for user approval of the specification before generating RTL. At users’ request, adapted the **DeepSeek Harness** workflow to run tasks faster and more efficiently. |
| **v3.1.0** | Improved RTL task coordination, **timing diagram** rendering, and WorkBuddy plugin support. |
| **v3.0.0** | Split specification, modeling, RTL generation, and verification into separate skills for models such as **GPT**, **Claude**, **DeepSeek**, and **Gemini**. At users’ request, added **support for ASIC design** and addressed issues with the workflow gates. |
| **v2.0.0** | Suited to less capable LLMs. Included installation scripts for **Codex**, **Claude**, **Gemini**, and **DeepSeek**. |
| **v1.2.0** | Users could review the module specification and WaveDrom **timing diagrams** before RTL generation to check handshakes, state transitions, and outputs cycle by cycle. |
| **v1.0.0** | The **Codex** skill could generate Verilog-2001 RTL from requirements, explain existing designs, and fix code using tool diagnostics. |

## Demo

Run `.\install.bat`, select `deepseek`, then enter this prompt in the `verilog` workspace in DeepSeek Harness.

```text
/readable-verilog-generator Design a 16-bit stereo I2S transmitter in Verilog.
```

The demo follows a 16-bit stereo I²S transmitter from frame timing and RTL generation through 498 cycles of verification to the specification and implementation manual.

The I²S reference implementation below was rebuilt from the demo specification and retested for 498 cycles. The three-stage SAD pipeline passed all 23 cycles against its Python model. The documents are in Chinese.

| Example | Specification | Design manual | Source and results |
|---|---|---|---|
| I²S transmitter | [PDF](skills/readable-verilog-spec/examples/i2s-tx/spec.pdf) · [Word](skills/readable-verilog-spec/examples/i2s-tx/spec.doc) · [Markdown](skills/readable-verilog-spec/examples/i2s-tx/spec.md) | [PDF](skills/readable-verilog-manual/examples/i2s-tx/manual.pdf) · [Word](skills/readable-verilog-manual/examples/i2s-tx/manual.doc) · [Markdown](skills/readable-verilog-manual/examples/i2s-tx/manual.md) | [Project](skills/readable-verilog-manual/examples/i2s-tx) · [Trace](skills/readable-verilog-manual/examples/i2s-tx/reports/simulation.txt) |
| Four-lane SAD | [PDF](skills/readable-verilog-spec/examples/sad4-pipeline/spec.pdf) · [Word](skills/readable-verilog-spec/examples/sad4-pipeline/spec.doc) · [Markdown](skills/readable-verilog-spec/examples/sad4-pipeline/spec.md) | [PDF](skills/readable-verilog-manual/examples/sad4-pipeline/manual.pdf) · [Word](skills/readable-verilog-manual/examples/sad4-pipeline/manual.doc) · [Markdown](skills/readable-verilog-manual/examples/sad4-pipeline/manual.md) | [Project](skills/readable-verilog-manual/examples/sad4-pipeline) · [Trace](skills/readable-verilog-manual/examples/sad4-pipeline/reports/simulation.txt) |
| Capture register | [PDF](skills/readable-verilog-spec/examples/capture-spec.pdf) · [Word](skills/readable-verilog-spec/examples/capture-spec.doc) · [Markdown](skills/readable-verilog-spec/examples/capture-spec.md) | — | [JSON](skills/readable-verilog-spec/examples/capture-spec.json) |

![I²S transmitter design in DeepSeek Harness, from installation and timing waveforms to verified RTL and PDF delivery](assets/readme/i2s-harness-session.gif)

### Video demo

https://github.com/user-attachments/assets/3ff66e55-d068-4ec1-a06a-190d8ece239f

## What it does

- Turn a module requirement into readable, synthesizable Verilog-2001 RTL.
- Track design progress, explore the schematic, edit RTL and discuss changes with the agent in a local browser.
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
| [Precision analysis and bit-width search](skills/readable-verilog-precision/SKILL.md) | With your approval, search fixed-point widths under error limits or compare candidate models cycle by cycle before writing RTL. |
| [Human–AI Schematic Workbench](skills/readable-verilog-schematic/SKILL.md) | Explore instances, processes and signal connections, edit source files, configure resets and review changes. |
| [RTL implementation](skills/readable-verilog-rtl-implement/SKILL.md) | Write a Verilog-2001 module from the confirmed specification. |
| [RTL editing](skills/readable-verilog-edit/SKILL.md) | Modify, repair or annotate existing Verilog. |
| [Compact procedural statements](skills/readable-verilog-compact/SKILL.md) | Load alongside RTL or testbench authoring to shorten conditional chains, case arms, task calls and loop bodies. |
| [Branch simplification](skills/readable-verilog-branch-simplify/SKILL.md) | Merge equivalent case or if/else arms while preserving priority and hold behavior. |
| [Combinational path pipelining](skills/readable-verilog-pipeline/SKILL.md) | Insert register stages in arithmetic chains, reductions and deep selectors. Verify latency, throughput, backpressure and priority. |
| [RTL functional grouping](skills/readable-verilog-classify/SKILL.md) | Group registers, nets, assignments and processes by function. Separate adjacent always blocks and document each one. |
| [Comparison optimization](skills/readable-verilog-compare-optimize/SKILL.md) | Evaluate threshold, equality and complementary predicate rewrites for equivalence, area and timing. |
| [Formatting](skills/readable-verilog-format/SKILL.md) | Preview diffs, switch between compact and relaxed styles and fill in missing named port comments. |
| [Static review](skills/readable-verilog-review/SKILL.md) | Check ports, drivers, combinational logic and handshakes. |
| [Verification](skills/readable-verilog-verify/SKILL.md) | Compile RTL, run a self-checking testbench and check coverage reports for source mismatches and anomalies. |
| [Debug](skills/readable-verilog-debug/SKILL.md) | Trace simulation mismatches and synthesis errors to the RTL. |
| [Bus interfaces](skills/readable-verilog-bus/SKILL.md) | Define ports, timing and transfer conditions for each protocol. |
| [State machines](skills/readable-verilog-fsm/SKILL.md) | Specify and review three-block FSMs, recovery and output timing. |
| [Always blocks](skills/readable-verilog-always/SKILL.md) | Check register ownership per clocked block and combinational path coverage. |
| [Verilog generate blocks](skills/readable-verilog-generate-block/SKILL.md) | Check elaboration conditions, indices, named hierarchy, and grouping inside each scope. |
| [Functions](skills/readable-verilog-function/SKILL.md) | Check return paths, local declarations, and combinational depth. |
| [Tasks](skills/readable-verilog-task/SKILL.md) | Check argument copy-out, timing controls, and side effects. |
| [FPGA vendors and tools](skills/readable-verilog-fpga/SKILL.md) | Confirm the vendor, select an EDA skill for the operation, and choose primitives or IP for the device family. |
| [Pango Design Suite](skills/readable-verilog-pds/README.md) | 14 skills for PDS design, Block Editor, generated examples, Fabric Debugger, DVIO, HMIC, HSST and PCIe. |
| [Anlogic TangDynasty](skills/readable-verilog-td/README.md) | 11 independent skills for TD design, ChipWatcher, DDR initialization, transceiver tests and PCIe training. |
| [Gowin EDA](skills/readable-verilog-gowin/README.md) | 13 skills for Gowin EDA, configurable reference designs, GAO/GVIO and DDR, SerDes and PCIe debugging. |
| [eHiway eLinx](skills/readable-verilog-elinx/README.md) | 7 skills covering eLinx project work and Bitprobe hardware capture. |
| [Efinix Efinity](skills/readable-verilog-efinity/README.md) | 13 skills covering Efinity design, board examples, logic capture, VIO, DDR, SerDes and PCIe. |
| [Lattice](skills/readable-verilog-lattice/README.md) | 15 skills across supported Diamond, Radiant, iCEcube2 and Propel workflows, including lint, assembly and hardware diagnostics. |
| [Microchip / Microsemi Libero SoC](skills/readable-verilog-libero/README.md) | 14 skills including reference-kit generation, SmartDesign assembly, Identify capture, SmartDebug, DDR and PCIe. |
| [Hercules Microelectronics Fuxi](skills/readable-verilog-fuxi/README.md) | 8 independent skills including Debug Insert on an AMV and live Debugware capture. |
| [Workspace](skills/readable-verilog-workspace/SKILL.md) | Set up project directories and organize source files. |
| [Manuals](skills/readable-verilog-manual/SKILL.md) | Write a standalone design and user manual and publish it alongside the specification and individual source guides. |

For a complete design, the main skill coordinates specification discussion, WaveDrom diagrams, an independent Python model, golden traces, RTL implementation, format, review and simulation. Reopening a specification invalidates its approval. See the [dispatcher guide](skills/readable-verilog-generator/references/dispatch.md) and [signal contract with timing example](skills/readable-verilog-spec/references/contract.md). Complete specification review uses a local WaveDrom CLI to render SVG.

After the independent model passes, the orchestrator asks whether to run [precision analysis and bit-width search](skills/readable-verilog-precision/references/usage.md). With your approval, it can search fixed-point formats under range and error limits or replay complete candidate models. The report distinguishes worst-case error for one signal from measured error on replayed samples. The sum of bit widths estimates storage only. Adopting a candidate requires a revised specification, approval and a new model run.

### Human–AI Schematic Workbench

Ask the agent to open the workbench when design starts, or run this command in the suite’s Python environment. Substitute your project path and design top.

```sh
python -m verilog_generator schematic --work-dir ./project --top my_top
```

Open the local URL printed in the terminal. The workbench checks RTL every five seconds. Structural changes trigger layout updates that preserve manual positions and bends. Progress comes from the project’s workflow records. You can also inspect a standalone RTL project.

- Double-click a module for parameters and ports, or right-click to explore its internals. Double-click an internal net to rename it or change its comment. Double-click an `always` or `assign` heading to edit the logic.
- Choose **Edit RTL** in the source view, preview the diff and press Ctrl+S to save. Configure synchronous or asynchronous resets with either polarity. Module overrides affect every instance of that definition. Check the affected connections and reset timing before saving.
- Saving writes to the project files. The agent reads your changes on the next dispatch. The revision panel shows review reasons, suggestions and questions. Replies and accepted suggestions go back to the agent for follow-up. See the [interaction guide](skills/readable-verilog-schematic/references/interaction.md).

## Install

For the eight EDA suites, see the [design and hardware debug coverage matrix](docs/skills/vendor-topic-coverage.md) for independent skill entries and device-specific limits.

Starting with v3.4.0, the maintained distributions are the default skill suite and the DeepSeek Harness plugin. WorkBuddy support ended with the v3.3.x series.

Clone the repository or extract the [installation ZIP](https://github.com/Eriemon/verilog-generator/releases). Run the command for your system from the root directory and select a platform when prompted.

- Windows: `.\install.bat` or `.\install.ps1`
- Linux / macOS (Bash 4.2+): `bash install.sh`

<details>
<summary>Command-line examples for Codex</summary>

```powershell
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

</details>

### DeepSeek Harness plugin

Install the plugin from npm, restart the web profile, and run `/readable-verilog-generator` in a conversation. For the TUI, replace `web` with `tui`.

```sh
dsh plugin --profile web add dsh-readable-verilog
```

For this checkout, run `python tools/package_dsh_plugin.py --out-dir dist`, then run the command below from `dist`. For a published version, use the TGZ filename from [GitHub Releases](https://github.com/Eriemon/verilog-generator/releases).

```sh
dsh plugin --profile web add ./dsh-readable-verilog-3.8.0.tgz
```

## Before you start

Prepare only the material that matches your task:

![What to prepare for a Verilog task](assets/readme/project-facts.png)

- **New module:** purpose, module name, ports, clock and reset semantics, cycle-by-cycle behavior, protocol rules, boundary cases, and the checks you expect.
- **Existing RTL review:** the `.v` files, relevant testbench or integration context, and the questions or risks you want reviewed.
- **Commenting or repair:** the original RTL, the diagnostic or log, the intended behavior, and whether the change must be comment-only or may change logic.
- **Simulation or external validation:** a usable testbench with expected outcomes, the simulator/tool environment, and any required project or remote access.

If something important is missing, the skill asks for it before making a consequential change.

## How to call it

The dispatcher distinguishes new designs, debugging existing RTL, and optimizing existing RTL before starting a workflow. Pass `--task-type design|debug|optimize` to select the route explicitly. For existing designs, pass `--source` in compilation order. Debugging starts from an as-built specification and failure evidence. Optimization starts from the original behavior, constraints, and target metric.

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

New module designs start with an approved specification and deliver the spec, RTL, verification results and a code design manual by default. Standalone reviews and formatting tasks retain their narrower scope.

![What you receive after the task](assets/readme/rule-rendering.png)

- readable Verilog-2001 source (`.v`);
- the specification (`spec/spec.md`) and a standalone [design and user manual](skills/readable-verilog-manual/references/design-manual.md) authored in `docs/manual.md` and published as `manual.md`, each with DOC and PDF copies
- separate source guides covering interfaces, timing, edge cases and reproduction steps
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
// Select the saturated output for each counter.
assign cnt_packet_o = (flag_packet_saturated | flag_packet_overflow_pending) ? 32'hFFFF_FFFF : reg_frame_total; // Clamp the packet count after overflow.
assign cnt_byte_o = (flag_byte_saturated | flag_byte_overflow_pending) ? 32'hFFFF_FFFF : reg_byte_total; // Clamp the valid-byte count after overflow.

//------------Output connections------------//
// Expose the counters through the user interface.
assign o_packet_count = cnt_packet_o;       // Report the saturated packet count.
assign o_byte_count = cnt_byte_o;           // Report the saturated byte count.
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

Jiyuan Liu and He Li · Southeast University · HIQC (Heterogeneous Intelligence and Quantum Computing Laboratory)

### Related research and future work

The third generation of Verilog Generator uses [Fibo](https://eriemon.github.io/fibo-fpt2026.html)’s methods for assigning roles, coordinating multiple tasks to design and refine RTL, and using EDA verification results and fault localization to guide revisions.

We plan to release an RTL agent that internalizes the design and verification skills in this suite. A separate paper describing that agent has been submitted.

### FPT 2026 paper citation

```bibtex
@inproceedings{liu2026fibo,
  author    = {Liu, Jiyuan and Gu, Fangtian and Tang, Yongming and Li, He},
  title     = {{Fibo}: A Role-Orchestrated Agentic Reasoning Framework for Autonomous {FPGA} {RTL} Design},
  booktitle = {2026 International Conference on Field Programmable Technology (FPT)},
  year      = {2026},
  month     = dec,
  address   = {Honolulu, Hawaii, USA}
}
```

### Software citation

If this skill supports your research, teaching, or engineering work, cite [CITATION.cff](CITATION.cff).

```bibtex
@software{liu_2026_verilog_generator,
  author       = {Liu, Jiyuan and Li, He},
  title        = {{Verilog Generator}: An Agent Skill for Verilog-2001 RTL Workflows},
  year         = {2026},
  version      = {3.8.0},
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
