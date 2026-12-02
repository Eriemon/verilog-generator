<p align="center">
  <a href="README.md"><strong>中文</strong></a>
  <span>&nbsp;|&nbsp;</span>
  <a href="README-EN.md">English</a>
</p>

<p align="center">
  <img src="assets/readme/hero-overview-cn.png" alt="Verilog Generator：从 RTL 意图到可审查交付" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="Apache-2.0 许可证" src="https://img.shields.io/badge/license-Apache--2.0-2ad4ee"></a>
  <img alt="VERSION v3.0.0" src="https://img.shields.io/badge/version-v3.0.0-8ce85d">
  <img alt="Verilog-2001" src="https://img.shields.io/badge/RTL-Verilog--2001-ffb85c">
  <img alt="Agent skill" src="https://img.shields.io/badge/target-agent%20skill-8ce85d">
</p>

<p align="center">
  <strong>可读 RTL → 行为清晰 → 交付可审查</strong><br>
  把设计意图交给 AI，先看行为预览，再获得可以检查和验证的结果。
</p>

Verilog Generator 是一个面向实际 Verilog-2001 工作的 agent skill。它可以根据需求创建模块，解释现有 RTL，补充语义注释，根据真实诊断修复问题，并运行任务真正需要的检查。

## 演示

运行 `.\install.bat`，选择 `deepseek`，然后在 DeepSeek Harness 的 `verilog` 工作区输入：

```text
/readable-verilog-generator 进行IIS的verilog设计
```

演示展示了 16 位立体声 I²S 主发送器的帧时序、RTL 生成和 498 拍对拍验证，最后列出规格 PDF 和实现手册 PDF。

![在 DeepSeek Harness 中安装技能、确认 I²S 时序、生成 RTL、逐拍验证并交付 PDF](assets/readme/i2s-harness-session.gif)

## 它有什么用

- 把模块需求转换为可读、可综合的 Verilog-2001 RTL。
- 从端口、时钟/复位、状态、时序和数据流解释现有模块。
- 在不悄悄改变 RTL 行为的前提下补充或改进语义注释。
- 根据编译器、lint、仿真器或工具日志修复现有设计。
- 在环境可用时准备 testbench 骨架或请求真实仿真结果。

技能会明确区分结果来源：静态审查、仿真、综合和硬件结果分别报告。没有实际运行的检查，不会被写成已经完成。

| 技能 | 用途 |
| --- | --- |
| [总调度](skills/readable-verilog-generator/SKILL.md) | 从规格确认到验证交付，按阶段调度各技能。 |
| [规格](skills/readable-verilog-spec/SKILL.md) | 定义端口和逐周期行为，用 WaveDrom 展示时序。 |
| [参考模型](skills/readable-verilog-model/SKILL.md) | 用独立的逐周期 Python 模型生成期望输出。 |
| [RTL 生成](skills/readable-verilog-generate/SKILL.md) | 按已确认的规格编写 Verilog-2001 模块。 |
| [RTL 编辑](skills/readable-verilog-edit/SKILL.md) | 修改、修复现有 Verilog 或补充注释。 |
| [排版](skills/readable-verilog-format/SKILL.md) | 预览并应用 Verilog 格式调整。 |
| [静态审查](skills/readable-verilog-review/SKILL.md) | 检查端口、驱动、组合逻辑和握手行为。 |
| [验证](skills/readable-verilog-verify/SKILL.md) | 编译 RTL 并运行自检 testbench。 |
| [故障定位](skills/readable-verilog-debug/SKILL.md) | 从仿真失配或综合报错追查对应的 RTL。 |
| [总线接口](skills/readable-verilog-bus/SKILL.md) | 按协议确定端口、时序和传输条件。 |
| [FPGA 资源](skills/readable-verilog-fpga/SKILL.md) | 为目标器件选用原语或 IP。 |
| [工作区](skills/readable-verilog-workspace/SKILL.md) | 建立工程目录，整理源文件。 |
| [手册](skills/readable-verilog-manual/SKILL.md) | 导出规格说明和实现手册。 |

## 完整设计调度

可直接查看[规格示例 PDF](skills/readable-verilog-spec/examples/capture-spec.pdf)及[可编辑的 Word DOC](skills/readable-verilog-spec/examples/capture-spec.doc)。规格明确每种输入组合对应的功能、波形与输出效果；调度器列出同阶段主责和协作技能，workspace 按阶段负责版本、源清单或交付路径。

总技能统筹规格讨论、WaveDrom、独立 Python 模型、golden、RTL 生成或编辑、排版、审查与逐周期对拍。规格矛盾退回用户讨论并重新确认；简单修改和专项检查保留轻量路径。见[调度说明](skills/readable-verilog-generator/references/dispatch.md)和[逐信号规格模板说明及波形示例](skills/readable-verilog-spec/references/contract.md)。完整规格验收使用本机 WaveDrom CLI 渲染 SVG。

## 安装

排版、审查、仿真、注释校验与规格流程的实际代码分别随对应技能的 `scripts/` 目录安装。

克隆 main 后，在仓库根运行 `.\install.bat`（Windows）或 `bash install.sh`（Linux/macOS，需 Bash 4.2+）即可安装。根目录的 RELEASE_RECEIPT.json 用于验证安装载荷。也可从 [v3.0.0 Release](https://github.com/Eriemon/verilog-generator/releases/tag/v3.0.0) 下载 verilog-suite-v3.0.0.zip，解压后使用相同入口。开发仓库环境可用 `python tools/setup_environment.py` 配置。十三个技能共用一份运行时。排版和审查使用装有 pyslang 12 的 Python，编译仿真使用 Icarus Verilog。

可直接调用 `readable-verilog-generator`, `readable-verilog-spec`, `readable-verilog-model`, `readable-verilog-generate`, `readable-verilog-edit`, `readable-verilog-format`, `readable-verilog-review`, `readable-verilog-verify`, `readable-verilog-debug`, `readable-verilog-workspace`, `readable-verilog-manual`, `readable-verilog-bus`, `readable-verilog-fpga`

在终端中直接运行 `.\install.bat`、`.\install.ps1` 或 `bash install.sh`，按菜单编号选择一个平台。自动化和 JSON 调用须显式指定平台。

正式安装会试转 Markdown 标题和表格，显示检测到的 Word 或 Writer 后端；ConvertFrom-Markdown 不可用时尝试 PowerShell 自带的 Markdig。

安装后，在总技能目录运行 `python -B scripts/check_environment.py`，一次自检技能布局、Python 依赖、Icarus、WaveDrom 和文档导出依赖。后续命令可直接复用报告中的解释器。

DeepSeek Harness 还可选择第三方插件：下载 [DSH 插件 TGZ](https://github.com/Eriemon/verilog-generator/releases/download/v3.0.0/dsh-readable-verilog-3.0.0.tgz)，在下载目录运行 `dsh plugin --profile web add ./dsh-readable-verilog-3.0.0.tgz`。插件注册同一套 13 个技能和运行时定位工具。[插件安装与使用](docs/plugins/deepseek-harness/index.md)

完整设计从 `dispatch --work-dir <工程> --goal "<交付目标和验收条件>"` 开始。首轮确认目标平台及代码注释语言（默认 Chinese，可选 English 或自定义）。正文与区域标题使用所选语言，模块头保留英中双语。读取阶段计划、当前负责人和完成条件；恢复任务时复用原目标。宿主支持 Goal 时，由主代理执行原生工具调用并核对回读。[目标与宿主联动](skills/readable-verilog-generator/references/host-goal.md)

安装时检查总技能已有的 `.venv`，逐项验证锁定库的版本和导入。健康环境直接复用；缺库时列出诊断，交互输入 `y` 修复，拒绝修复返回 1。尚无环境时可选择创建或跳过。之后可从总技能目录运行 `python scripts/setup_environment.py --env-dir .venv` 补建。以后在任何 RTL 工程用该脚本的绝对路径加 `--check` 获取同一解释器。仓库和发布包都在 `assets/offline/windows-x64-cp311/wheelhouse/` 保存 Windows x64 / CPython 3.11 的离线依赖。构建发布包用 `python tools/install_suite.py --package <新目录>`。离线分发时解压 Release 安装 ZIP，在解压目录运行 `install.bat`；匹配的解释器自动使用这份 wheel。目标机需有兼容 Python 和本地 Icarus。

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

真实入口写入时，如果目标已存在会自动备份后再替换；`DryRun` 永远不会写入。源码安装校验收据列出的载荷；独立安装包校验全部文件。安装说明见 `docs/tools/install_suite.md`。

## 需要准备什么

根据任务准备相应材料即可：

![Verilog 任务需要准备的材料](assets/readme/project-facts-cn.png)

- **新建模块：** 功能、模块名、端口、时钟和复位语义、逐周期行为、协议规则、边界情况，以及你希望执行的检查。
- **审查现有 RTL：** `.v` 文件、相关 testbench 或集成背景，以及希望重点检查的问题。
- **补充注释或修复：** 原始 RTL、诊断信息或日志、期望行为，以及本次只能改注释还是允许修改逻辑。
- **仿真或外部验证：** 含有期望结果的可用 testbench、仿真器/工具环境，以及必要的工程或远程访问条件。

如果缺少会影响结果的重要信息，技能会先询问，不会直接做出高影响修改。

## 如何调用

直接用自然语言描述任务即可。下面的示例可以复制后修改：

```text
使用 $readable-verilog-generator 创建一个 Verilog-2001 AXI-Stream 数据包计数器。
先询问缺少的接口和时序信息，再展示模块 Spec 和 WaveDrom 行为预览，
等我确认后再生成 RTL。
```

```text
使用 $readable-verilog-generator 审查这份 RTL 的复位行为、握手错误、位宽问题、
命名、注释和综合风险。只输出审查结果，不修改文件。
```

```text
使用 $readable-verilog-generator 为这份 Verilog 文件补充语义注释。
保留所有 RTL token，并展示仅注释变化的校验结果。
```

```text
使用 $readable-verilog-generator 根据附带的仿真日志诊断并修复这个模块。
先展示拟议修改和验证结果，再写入最终文件。
```

## 先预览并确认，再生成

对于新模块或会改变行为的修复，先要求 AI 给出预览，再要求写入最终 RTL。预览至少应让以下内容清楚可见：

![生成前的预览与确认](assets/readme/design-profile-cn.png)

1. 接口、端口方向和位宽、时钟以及复位行为。
2. 状态转换、握手条件、数据路径时序和边界情况。
3. 至少一个展示逐周期行为的 WaveDrom 场景。
4. 将要执行的检查，以及每种结果能够证明什么。

确认前先核对预览是否符合你的设计意图。如果不符合，就修改需求并重新预览；未确认的理解不能直接当作最终设计。

## 最终得到什么

根据任务不同，交付结果可以包括：

![Verilog 任务完成后得到的结果](assets/readme/rule-rendering-cn.png)

- 可读的 Verilog-2001 源文件（`.v`）；
- 正式规格说明（`spec/spec.md`）；
- WaveDrom 行为文件（`.json` 和渲染后的 `.svg`）；
- 按需生成或更新的 testbench；
- 只包含实际运行检查结果的审查、修复、静态检查、仿真或工具报告；
- 对剩余假设、警告和未验证范围的简洁说明。

## 审查并交付

![可审查的交付](assets/readme/evidence-guard-cn.png)

接受交付前，先查看生成的文件和实际运行过的检查；剩余假设与未验证范围应保持清楚可见。

## 结果示例

下面的示例是一个 32 位 AXI-Stream 计量器。它只在 `TVALID` 与 `TREADY` 完成传输后统计字节，在完成传输的 `TLAST` 上统计数据包，并在达到上限后饱和，不发生回卷。

```verilog
// AXI-Stream 事务判定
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

**[查看完整注释源码 →](assets/examples/readme/axis_packet_meter.v)**

| 示例检查 | 结果 |
| --- | ---: |
| Formatter AST | `PASS` |
| 可读性、注释、命名、Profile | `PASS` |
| 错误 | `0` |
| 严格警告 | `0` |

> 这里是公开示例的静态结果，不代表已经运行仿真器、综合工具、硬件目标或远程环境。

## Star 历史

<a href="https://www.star-history.com/?repos=Eriemon/verilog-generator&amp;type=date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=Eriemon/verilog-generator&amp;type=date&amp;theme=dark">
    <img alt="Eriemon/verilog-generator 的 GitHub Star 数量变化" src="https://api.star-history.com/chart?repos=Eriemon/verilog-generator&amp;type=date">
  </picture>
</a>

## 作者与引用

Jiyuan Liu、He Li · Southeast University（东南大学）· HIQC（Heterogeneous Intelligence and Quantum Computing Laboratory）

如果本技能支持了你的研究、教学或工程工作，请引用 [CITATION.cff](CITATION.cff)。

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
  <a href="skills/readable-verilog-generator/SKILL.md">技能详情</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="LICENSE">Apache License 2.0（Apache-2.0）</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="CITATION.cff">引用</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="mailto:erie@seu.edu.cn">联系</a>
</p>
