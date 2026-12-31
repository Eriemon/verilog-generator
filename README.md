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
  <img alt="VERSION v3.8.0" src="https://img.shields.io/badge/version-v3.8.0-8ce85d">
  <img alt="测试版" src="https://img.shields.io/badge/测试版-4374cb">
  <img alt="Verilog-2001" src="https://img.shields.io/badge/RTL-Verilog--2001-ffb85c">
  <img alt="Agent skill" src="https://img.shields.io/badge/target-agent%20skill-8ce85d">
</p>

<p align="center">
  <strong>可读 RTL → 行为清晰 → 交付可审查</strong><br>
  把设计意图交给 AI，先看行为预览，再获得可以检查和验证的结果。
</p>

Verilog Generator 是一个面向实际 Verilog-2001 工作的 agent skill。它可以根据需求创建模块，解释现有 RTL，补充语义注释，根据真实诊断修复问题，并运行任务真正需要的检查。

## 预告

<table>
  <thead>
    <tr>
      <th width="136">功能</th>
      <th>主要变化</th>
      <th width="200">研发进度</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center"><strong>原理图设计</strong></td>
      <td>人机原理图交互工作台已随 v3.8.0 测试版提供。集成 DeepSeek Harness插件还在测试中，祝大家2027年新年快乐。</td>
      <td align="center">内测中<br>预计 2027 年 1 月上线</td>
    </tr>
    <tr>
      <td align="center"><strong>自进化设计</strong></td>
      <td>自动分析用户的操作习惯，持续微调 Skill，使其逐步适应个人需求，并在本地数据库中记录每次调整。</td>
      <td align="center">内测中<br>预计 2027 年 1 月上线</td>
    </tr>
    <tr>
      <td align="center"><strong>板卡支持设计</strong></td>
      <td>优先为广泛使用的板卡提供板级支持包，根据目标板卡自动生成 XDC、SDC 等约束文件。</td>
      <td align="center">内测中<br>预计 2027 年 2 月上线</td>
    </tr>
    <tr>
      <td align="center"><strong>架构设计</strong></td>
      <td>在编写 Spec 前引入架构师流程，结合架构设计知识库制定方案。架构图可由用户手绘或由 AI 根据提示词生成，用于指导多份 Spec 和多个 RTL 模块的设计。</td>
      <td align="center">内测中<br>预计 2027 年 3 月上线</td>
    </tr>
    <tr>
      <td align="center"><strong>时序调优设计</strong></td>
      <td>Agent 根据时序报告定位未满足时序要求的路径，针对这些路径微调设计，帮助实现时序收敛。</td>
      <td align="center">内测中<br>预计 2027 年 4 月上线</td>
    </tr>
  </tbody>
</table>

## 历史

| 版本 | 主要变化 |
| :---: | --- |
| &#8199;**v3.8.0**&#8199;<br>测试版 | 新增[人机原理图交互工作台](skills/readable-verilog-schematic/SKILL.md)，跟踪任务进度和模块连接，自动布局时保留手动调整。支持参数写回、信号改名、逻辑块和整页 RTL 编辑，以及工程级和模块级复位配置。用户可查看代码差异、审阅理由与建议，并回复 AI。修复短赋值无故换行、模块实例化注释丢失等问题。新增生成的手册pdf可按已有报告补充测试台、仿真、覆盖率、综合与实现资源、时序及 Fmax。 |
| **v3.7.0** | 新增精度分析与量化位宽搜索，可在编写 RTL 前比较候选位宽和误差。Spec 补充计算推导、流水线伪代码和架构图，Manual 按模块使用、详细设计和验证流程独立编写。优化两册 PDF 的目录导航、图表、公式和参考资料。 |
| **v3.7.0**<br>测试版 | 按照用户诉求，增加安路科技、高云半导体、中科亿海微、易灵思、紫光同创、京微齐力、Lattice 和 Microchip 八家 FPGA 厂商工具可独立安装的 EDA 子技能，覆盖工程创建、IP 配置、仿真、时序及板级调试。同时支持按需调用 AMD/Xilinx 的 Ross AI 技能和 Altera 的 QuartusIQ 技能。需要安装时，用户可请求 Agent 从 AMD/Xilinx 官方仓库或 Altera 官方技能包自动安装所需技能。 |
| **v3.6.0** | 按用户诉求，新增 `generate` 展开块、`function`、`task` 子技能，增强对 Linux 版本的支持，针对 Codex 版本做定制性提效加速适配。 |
| **v3.4.0** | **FPGA 厂商（10 家）**：AMD/Xilinx（赛灵思）、Altera（阿尔特拉）、紫光同创、安路科技、高云、京微齐力、易灵思、中科亿海微、Lattice（莱迪思）、Microchip/Microsemi（微芯/美高森美）。增强了对这些厂商的 FPGA 设计适配。可按器件系列选择**厂商专用原语**，如 AMD/Xilinx 7 系列的 `DSP48E1` 和高云 GW2A 的 `MULT18X18`，并按目标接口核对**引脚和时序约束**。 |
| **v3.3.0** | **DeepSeek Harness** 插件上架 npm。搜索 `dsh-readable-verilog@3.3.0` 即可安装该版本，也可运行 `dsh plugin --profile web add dsh-readable-verilog@3.3.0`。 |
| **v3.2.0** | 为新设计、已有 RTL 排错和优化分别提供工作流，并在生成新设计前检查用户是否已确认规格。按照用户诉求增加了对 **DeepSeek Harness** 任务流程提速、提效的适配。 |
| **v3.1.0** | 改进 RTL 任务调度、时序波形渲染和 WorkBuddy 插件支持。 |
| **v3.0.0** | 将规格、建模、RTL 生成和验证拆分为独立技能，适配 **GPT**、**Claude**、**DeepSeek**、**Gemini** 等模型。按照用户诉求增加了**对 ASIC 设计的适配**，优化调整了门禁问题。 |
| **v2.0.0** | 适合能力较弱的 LLM，提供 **Codex**、**Claude**、**Gemini** 和 **DeepSeek** 的安装脚本。 |
| **v1.2.0** | 生成 RTL 前可先审阅模块规格和 WaveDrom **时序图**，逐拍核对握手、状态转换和输出行为。 |
| **v1.0.0** | 以 **Codex** 技能形式提供 Verilog-2001 开发支持，可根据需求生成 RTL、解释现有设计，并根据工具诊断修复代码。 |

## 演示

运行 `.\install.bat`，选择 `deepseek`，然后在 DeepSeek Harness 的 `verilog` 工作区输入：

```text
/readable-verilog-generator 进行IIS的verilog设计
```

演示展示了 16 位立体声 I²S 主发送器的帧时序、RTL 生成和 498 拍对拍验证，最后列出规格 PDF 和实现手册 PDF。

下方的 I²S 参考实现按演示规格重建，重新自检通过 498 拍。SAD 三级流水线的 23 拍输出均与 Python 参考模型一致。

| 示例 | 规格书 | 设计与使用手册 | 源码与结果 |
|---|---|---|---|
| I²S 双声道发送器 | [PDF](skills/readable-verilog-spec/examples/i2s-tx/spec.pdf) · [Word](skills/readable-verilog-spec/examples/i2s-tx/spec.doc) · [Markdown](skills/readable-verilog-spec/examples/i2s-tx/spec.md) | [PDF](skills/readable-verilog-manual/examples/i2s-tx/manual.pdf) · [Word](skills/readable-verilog-manual/examples/i2s-tx/manual.doc) · [Markdown](skills/readable-verilog-manual/examples/i2s-tx/manual.md) | [工程](skills/readable-verilog-manual/examples/i2s-tx) · [逐拍记录](skills/readable-verilog-manual/examples/i2s-tx/reports/simulation.txt) |
| 四路像素绝对差和 | [PDF](skills/readable-verilog-spec/examples/sad4-pipeline/spec.pdf) · [Word](skills/readable-verilog-spec/examples/sad4-pipeline/spec.doc) · [Markdown](skills/readable-verilog-spec/examples/sad4-pipeline/spec.md) | [PDF](skills/readable-verilog-manual/examples/sad4-pipeline/manual.pdf) · [Word](skills/readable-verilog-manual/examples/sad4-pipeline/manual.doc) · [Markdown](skills/readable-verilog-manual/examples/sad4-pipeline/manual.md) | [工程](skills/readable-verilog-manual/examples/sad4-pipeline) · [逐拍记录](skills/readable-verilog-manual/examples/sad4-pipeline/reports/simulation.txt) |
| 带使能寄存器 | [PDF](skills/readable-verilog-spec/examples/capture-spec.pdf) · [Word](skills/readable-verilog-spec/examples/capture-spec.doc) · [Markdown](skills/readable-verilog-spec/examples/capture-spec.md) | — | [JSON](skills/readable-verilog-spec/examples/capture-spec.json) |

![在 DeepSeek Harness 中安装技能、确认 I²S 时序、生成 RTL、逐拍验证并交付 PDF](assets/readme/i2s-harness-session.gif)

### 视频演示

https://github.com/user-attachments/assets/3ff66e55-d068-4ec1-a06a-190d8ece239f

## 它有什么用

- 把模块需求转换为可读、可综合的 Verilog-2001 RTL。
- 在本地网页跟踪设计进度，查看原理图，编辑 RTL 并与 AI 讨论修改。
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
| [精度分析与量化位宽搜索](skills/readable-verilog-precision/SKILL.md) | 经用户确认后，在编写 RTL 前按误差限搜索定点位宽，或逐拍比较候选模型。 |
| [人机原理图交互工作台](skills/readable-verilog-schematic/SKILL.md) | 浏览实例层次、过程块和信号连接，编辑源码、配置复位并查看修订记录。 |
| [RTL 实现](skills/readable-verilog-rtl-implement/SKILL.md) | 按已确认的规格编写 Verilog-2001 模块。 |
| [RTL 编辑](skills/readable-verilog-edit/SKILL.md) | 修改、修复现有 Verilog 或补充注释。 |
| [Verilog 代码压缩](skills/readable-verilog-compact/SKILL.md) | 写 RTL 或测试台时同步装载，收紧条件链、case 项、任务调用和循环体。 |
| [分支化简](skills/readable-verilog-branch-simplify/SKILL.md) | 合并等效的 case 或 if/else 分支，核对优先级、保持行为与分支数。 |
| [组合长路径流水化](skills/readable-verilog-pipeline/SKILL.md) | 对算术链、循环归约及深优先选择器分级打拍，核对延迟、吞吐、反压和分支优先级。 |
| [RTL 代码分类](skills/readable-verilog-classify/SKILL.md) | 按职责归组 reg、wire、assign 和 always，分隔相邻过程并逐块说明用途。 |
| [比较判断优化](skills/readable-verilog-compare-optimize/SKILL.md) | 检查阈值、相等译码与互补判断的等价范围，比较资源和时序。 |
| [排版](skills/readable-verilog-format/SKILL.md) | 预览排版差异，双向切换紧凑版和宽松版，补齐具名实例端口注释。 |
| [静态审查](skills/readable-verilog-review/SKILL.md) | 检查端口、驱动、组合逻辑和握手行为。 |
| [验证](skills/readable-verilog-verify/SKILL.md) | 编译 RTL，运行自检 testbench，核查已有覆盖率报告的来源和异常值。 |
| [故障定位](skills/readable-verilog-debug/SKILL.md) | 从仿真失配或综合报错追查对应的 RTL。 |
| [总线接口](skills/readable-verilog-bus/SKILL.md) | 按协议确定端口、时序和传输条件。 |
| [状态机](skills/readable-verilog-fsm/SKILL.md) | 确定三段式 FSM、合法转移、恢复和输出拍序。 |
| [always 块](skills/readable-verilog-always/SKILL.md) | 按时序块核对寄存器写入、复位和使能，检查组合路径覆盖。 |
| [generate 展开块](skills/readable-verilog-generate-block/SKILL.md) | 规范展开条件、生成索引、命名层次和块内分组。 |
| [function 块](skills/readable-verilog-function/SKILL.md) | 核对返回值覆盖、局部声明和组合路径。 |
| [task 块](skills/readable-verilog-task/SKILL.md) | 核对形参写回、时序控制及调用副作用。 |
| [FPGA 厂商与工具](skills/readable-verilog-fpga/SKILL.md) | 确认厂商，按操作选择 EDA 技能，按器件系列选用原语或 IP。 |
| [紫光同创 PDS](skills/readable-verilog-pds/README.md) | 14 项。现有工程流程，并含 Block Editor、参考设计、Fabric Debugger、DVIO、HMIC、HSST 与 PCIe。 |
| [安路 TangDynasty](skills/readable-verilog-td/README.md) | 11 项。TD 工程与 ChipWatcher、DDR3 初始化、PH 系列 SerDes 和 PCIe 训练诊断。 |
| [高云云源](skills/readable-verilog-gowin/README.md) | 13 项。云源工程、PicoRV32 参考设计、GAO/GVIO 与 DDR、SerDes、PCIe 板上诊断。 |
| [中科亿海微 eLinx](skills/readable-verilog-elinx/README.md) | 7 项。亿灵思工程流程和 Bitprobe 板上采集。 |
| [易灵思 Efinix · Efinity](skills/readable-verilog-efinity/README.md) | 13 项。Efinity 工程、IP 配套示例生成，以及 Debugger、VIO、DDR、收发器与 PCIe。 |
| [Lattice](skills/readable-verilog-lattice/README.md) | 15 项。按 Diamond、Radiant、iCEcube2 或 Propel 的适用范围进入；含 RTL lint、系统组装和板上诊断。 |
| [Microchip / Microsemi Libero SoC](skills/readable-verilog-libero/README.md) | 14 项。含参数化参考工程、SmartDesign、Identify、SmartDebug、DDR 与收发器/PCIe 诊断。 |
| [京微齐力 Fuxi](skills/readable-verilog-fuxi/README.md) | 8 项。HPR 工程、Debug Insert 自动插核和 Real Time Debug 采集。 |
| [工作区](skills/readable-verilog-workspace/SKILL.md) | 建立工程目录，整理源文件。 |
| [手册](skills/readable-verilog-manual/SKILL.md) | 独立编写模块设计与使用手册，出版规格书、设计手册及逐文件说明。 |

## 完整设计调度

八家 EDA 的技能入口、适用器件和待核实专题见[设计与板级调试对照表](docs/skills/vendor-topic-coverage.md)。

调度器先按交付目标区分新设计、已有 RTL 排错和已有 RTL 优化。CLI 可传 `--task-type design|debug|optimize`；后两类按编译顺序传 `--source`。排错从现状规格和首个故障证据开始，优化从原版行为和目标指标基线开始。

规格明确每种输入组合对应的功能、波形与输出效果；调度器列出同阶段主责和协作技能，workspace 按阶段负责版本、源清单或交付路径。

总技能统筹规格讨论、WaveDrom、独立 Python 模型、golden、RTL 实现或编辑、排版、审查与逐周期对拍。规格矛盾退回用户讨论并重新确认；简单修改和专项检查保留轻量路径。见[调度说明](skills/readable-verilog-generator/references/dispatch.md)和[逐信号规格模板说明及波形示例](skills/readable-verilog-spec/references/contract.md)。完整规格验收使用本机 WaveDrom CLI 渲染 SVG。

独立模型通过检查后，调度器会询问是否进行[精度分析与量化位宽搜索](skills/readable-verilog-precision/references/usage.md)。同意后可按合法范围和误差上限搜索定点格式，或回放多组候选模型。报告区分单信号全范围误差与整机样本误差，位宽之和只用于估算存储需求。采用候选前需重新确认规格并建模。

### 人机原理图交互工作台

在套件 Python 环境中运行以下命令，将工程路径和设计顶层替换为实际值。也可以直接请 AI 在设计开始时打开工作台。

```sh
python -m verilog_generator schematic --work-dir ./project --top my_top
```

打开终端打印的本机地址。工作台每 5 秒检查 RTL，结构变化后重排未手调的节点，保留手动位置和折点。任务进度取自工程调度记录。只有 RTL 的工程也可查看原理图。

- 双击模块查看参数和端口，右键进入内部。双击内部连线可修改信号名称和注释，双击 `always` 或 `assign` 标题可编辑逻辑。
- 在 **RTL 源码** 页点击 **编辑 RTL**，预览差异后按 Ctrl+S 保存。**复位配置** 支持同步或异步、高或低有效。模块设置作用于该定义的所有实例，保存前请核对关联接线及复位时序。
- 保存会写回工程文件。AI 在下次调度时读取修订，你可以在 **用户修订记录** 中查看理由、建议和问题并回复。采纳建议会把决定交给 AI 处理。详见[工作台操作说明](skills/readable-verilog-schematic/references/interaction.md)。

## 安装

从 v3.4.0 起，维护默认技能包和 DeepSeek Harness 插件。WorkBuddy 支持截至 v3.3.x。

克隆仓库或解压[安装包 ZIP](https://github.com/Eriemon/verilog-generator/releases)，在根目录运行对应命令，按提示选择平台。

- Windows：`.\install.bat` 或 `.\install.ps1`
- Linux / macOS（Bash 4.2+）：`bash install.sh`

<details>
<summary>命令行示例（以 Codex 为例）</summary>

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

### DeepSeek Harness 插件

从 npm 安装插件，重启 web profile 后，在对话中调用 `/readable-verilog-generator`。TUI 用户将 `web` 换成 `tui`。

```sh
dsh plugin --profile web add dsh-readable-verilog
```

使用当前源码时，先运行 `python tools/package_dsh_plugin.py --out-dir dist`，进入 `dist` 后执行下方命令。已发布版本的 TGZ 也可从 [GitHub Releases](https://github.com/Eriemon/verilog-generator/releases) 获取，安装时使用下载文件的实际名称。

```sh
dsh plugin --profile web add ./dsh-readable-verilog-3.8.0.tgz
```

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

新模块设计默认先确认 spec，最终交付规格书、RTL、验证结果和代码设计手册；单次审查或排版按专项范围交付。

![Verilog 任务完成后得到的结果](assets/readme/rule-rendering-cn.png)

- 可读的 Verilog-2001 源文件（`.v`）；
- 规格书（`spec/spec.md`）与独立的[设计与使用手册](skills/readable-verilog-manual/references/design-manual.md)（工程源稿 `docs/manual.md`，发布目录中的 `manual.md`），两册均附 DOC 和 PDF。
- 按源码路径单独交付的维护说明，包含接口、时序、边界条件和复现方法。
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
//饱和统计输出选择
assign cnt_packet_o = (flag_packet_saturated | flag_packet_overflow_pending) ? 32'hFFFF_FFFF : reg_frame_total; // 饱和后钳位数据包计数
assign cnt_byte_o = (flag_byte_saturated | flag_byte_overflow_pending) ? 32'hFFFF_FFFF : reg_byte_total; // 饱和后钳位有效字节计数

//---------------输出信号连线---------------//
//用户接口--统计控制与读出
assign o_packet_count = cnt_packet_o;       // 桥接已钳位的数据包计数
assign o_byte_count = cnt_byte_o;           // 桥接已钳位的有效字节计数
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

### 相关论文与后续工作

第三代Verilog Generator 的设计使用了 [Fibo](https://eriemon.github.io/fibo-fpt2026.html) 中按角色分工、多任务编排设计和改进RTL、利用 EDA 验证结果和问题定位等指导修订的方法。

我们计划推出将本套件中的设计与验证技能内化为自身能力的 RTL Agent。介绍该 Agent 的后续论文已投稿。

### FPT 2026 论文引用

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

### 软件引用

如果本技能支持了你的研究、教学或工程工作，请引用 [CITATION.cff](CITATION.cff)。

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
  <a href="skills/readable-verilog-generator/SKILL.md">技能详情</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="LICENSE">Apache License 2.0（Apache-2.0）</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="CITATION.cff">引用</a>
  <span>&nbsp;&bull;&nbsp;</span>
  <a href="mailto:erie@seu.edu.cn">联系</a>
</p>
