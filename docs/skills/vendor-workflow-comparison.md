# 八组独立 EDA 技能的功能范围核对

本页记录首批 54 个既有专题的历史对照。后续 18 类 × 八个软件组的全量映射、补充专题与未确认的入口见[设计与硬件能力矩阵](vendor-topic-coverage.md)。

输入为用户提供的 QuartusIQ Skills 解压目录（21 份 SKILL.md）、ROSS-AI 七个 Vivado 专题正文，以及本仓库 54 个入口、其本地脚本与案例。本文记录改动的依据；第三方正文、工程模板和脚本均未打入技能包。

## 参考正文与可迁移的工程问题

| QuartusIQ 正文 | 对照的 Vivado 专题 | 核实后采用的做法 |
|---|---|---|
| `project-creation/altera-git` | revision-control | 区分受控源与可再生产物，检查忽略规则与间接依赖，在干净目录按顺序恢复并与基准比较。 |
| `design-creation/altera-ip-cli` | ip-configurator | 分开检查目录身份、参数与组合、生成文件、工程登记和父模块绑定；综合模型与仿真模型各自验收。 |
| `debug/quartus-add-signal-tap`、`debug/quartus-signal-tap` | netlist-debug-insert | 两份正文对 STP 的生成路径各有侧重。提取用户目标、节点来源、位序、采样约束、工程启用、编译及采集的分阶段证据；不将其默认深度或 QSF 指令移植到其他 EDA。 |
| `design-closure/quartus-sdc` | timing-methodology-checks | 从实际对象与路径检查约束生效，区分“约束被读入”和“对目标路径产生作用”。 |
| `vds-rtl-import` 与工程清单专题 | spec-generator、rtl-elaboration-analysis | 区分功能接口与实现身份，核对活动源、时钟/复位关联与实际层次；厂商导入命令只用于所属工具。 |
| 模型与库生成步骤（IP CLI） | simulate-rtl | 区分生成模型与实际加载的模型，按本次测试根与终止判据判断，保留第一个失败阶段。 |

工程重建、IP 配置及两种 Signal Tap 入口的 SHA-256 如下：

- `altera-git/SKILL.md`：`d53af3b631f9f4e88d1d1948ae4fdb85301a42b752422885a5f010f95f4f3b27`
- `altera-ip-cli/SKILL.md`：`3df27ae3faf9956a4d6e76566da2f4bca1e9db4d6a6589cb8836a2bfedbb6922`
- `quartus-add-signal-tap/SKILL.md`：`eced081b93278b92058a493125cf0c9d454c740fc5abe0320bb1119bf399715d`
- `quartus-signal-tap/SKILL.md`：`ccd3581339cdb62d97d71089672483b236c1f9702d49cebfbd70b17b752d2511`

## 逐项处理

每一行对应一个独立安装单元；链接为本仓库的主入口。主入口保留真实工程的操作、工具边界、验收与官方依据，具体参数、初始化数据、固定工具命令和负例放在该单元的 examples/workflows.md。

### td

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-td/readable-verilog-td-spec-generator/SKILL.md) | 从板级目标、逻辑根和 ADC/SDC 推到可验证需求。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-td/readable-verilog-td-ip-configurator/SKILL.md) | 以 IPC/包装核对新建、修改与再生；BRAM 几何检查只是分支。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-td/readable-verilog-td-simulate-rtl/SKILL.md) | 区分器件模型、编译/展开和按拍检查。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-td/readable-verilog-td-rtl-elaboration-analysis/SKILL.md) | 沿 TD 当前源集从诊断回溯到父实例。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-td/readable-verilog-td-timing-methodology-checks/SKILL.md) | 按角和域分别核对时钟、例外及端点覆盖。 |
| [网表调试探针配置与验证](../../skills/readable-verilog-td/readable-verilog-td-netlist-debug-insert/SKILL.md) | 新增原生 CWC 单元、器件、采样边沿、深度比较；BIT/BID 作为引用报告。 |
| [工程移交与干净重建](../../skills/readable-verilog-td/readable-verilog-td-revision-control/SKILL.md) | 新增 AL 直接输入移交边界检查，区分工程目录和移交根；保留导出 Tcl 重放。 |

### gowin

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-gowin/readable-verilog-gowin-spec-generator/SKILL.md) | 分别描述功能契约、CST 电气绑定和 SDC 预算。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-gowin/readable-verilog-gowin-ip-configurator/SKILL.md) | 新增任意单实例属性字典入口；保留 ROM 脚本作演练。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-gowin/readable-verilog-gowin-simulate-rtl/SKILL.md) | 从活动仿真源及逻辑库确定实际 DUT。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-gowin/readable-verilog-gowin-rtl-elaboration-analysis/SKILL.md) | 以启用文件、包含路径和首次原生错误为依据。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-gowin/readable-verilog-gowin-timing-methodology-checks/SKILL.md) | 区分约束预算、默认时钟与 P&R 的真实裕量。 |
| [网表调试探针配置与验证](../../skills/readable-verilog-gowin/readable-verilog-gowin-netlist-debug-insert/SKILL.md) | 分别核对 .gao 与当前网表、触发与采集配置，保持工程启用与实现证据独立。 |
| [工程移交与干净重建](../../skills/readable-verilog-gowin/readable-verilog-gowin-revision-control/SKILL.md) | 同一工程重放入口按用户目标选择 syn、pnr、all，原调用仍默认综合。 |

### elinx

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-elinx/readable-verilog-elinx-spec-generator/SKILL.md) | 按可观测功能、延迟和持续吞吐建立独立验收项。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-elinx/readable-verilog-elinx-ip-configurator/SKILL.md) | 以器件生成器与上层契约为主；RAM 图像与 FIFO 分别作为案例。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-elinx/readable-verilog-elinx-simulate-rtl/SKILL.md) | 按 RTL、原生 IP、网表分别选模型与完成判据。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-elinx/readable-verilog-elinx-rtl-elaboration-analysis/SKILL.md) | 区分综合失败、后端缺件及模拟器缺库。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-elinx/readable-verilog-elinx-timing-methodology-checks/SKILL.md) | 沿实际网表解释 SDC 与报告缺项。 |
| [工程移交与干净重建](../../skills/readable-verilog-elinx/readable-verilog-elinx-revision-control/SKILL.md) | 按综合与后端交接重建；VQM 示例不作为唯一产物格式。 |

### efinity

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-efinity/readable-verilog-efinity-spec-generator/SKILL.md) | 区分 fabric、器件外设、XML 目标和约束对象。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-efinity/readable-verilog-efinity-ip-configurator/SKILL.md) | 目录查询之外补单实例原生生成、验证和新包装检查；工程注册单独读回。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-efinity/readable-verilog-efinity-simulate-rtl/SKILL.md) | 以 rtlsim 或对应网表阶段、测试顶层与用户用例为入口。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-efinity/readable-verilog-efinity-rtl-elaboration-analysis/SKILL.md) | 展开 XML 中直接源及 .f，再追实例与声明。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-efinity/readable-verilog-efinity-timing-methodology-checks/SKILL.md) | 先确认模型、合并约束和 STA 命令所用的布线结果。 |
| [网表调试探针配置与验证](../../skills/readable-verilog-efinity/readable-verilog-efinity-netlist-debug-insert/SKILL.md) | 新增向导 JSON 核/深度/完整探针集合检查；时钟、触发和位流仍需另验。 |
| [工程移交与干净重建](../../skills/readable-verilog-efinity/readable-verilog-efinity-revision-control/SKILL.md) | 将接口再生、IP 再生、XML 与约束顺序放入主流程。 |

### pds

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-pds/readable-verilog-pds-spec-generator/SKILL.md) | 通用结构、连接及未决项先行；两级流水的 JSON 仅在演练使用。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-pds/readable-verilog-pds-ip-configurator/SKILL.md) | 从固定 FIFO 标题改为完整配置流程；新增只读目录发现与目标参数化原生生成。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-pds/readable-verilog-pds-simulate-rtl/SKILL.md) | 区分纯 RTL、GTP 和生成 IP，不以 LUT 或 FIFO 限制任务。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-pds/readable-verilog-pds-rtl-elaboration-analysis/SKILL.md) | 日志优先或从工程获得日志；首错与 Compile 完成行分开。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-pds/readable-verilog-pds-timing-methodology-checks/SKILL.md) | 从完整 RTR 核对周期、同域端点、两种检查与报告完整性。 |
| [网表调试探针配置与验证](../../skills/readable-verilog-pds/readable-verilog-pds-netlist-debug-insert/SKILL.md) | 通用 Inserter 主流程与受限端口自动化分开；明确 FIC 注册、dev_map 和上板边界。 |
| [工程移交与干净重建](../../skills/readable-verilog-pds/readable-verilog-pds-revision-control/SKILL.md) | 以工程导出 Tcl、列出的再生输入和本轮完成动作验收；示例工程移出正文。 |

### fuxi

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-fuxi/readable-verilog-fuxi-spec-generator/SKILL.md) | 区分 HPR 身份、AOC 物理输入、SDC 与板卡依据。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-fuxi/readable-verilog-fuxi-ip-configurator/SKILL.md) | 按器件选择 IP Wizard 模型；PLL、FIFO、Debugware 不作共同前提。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-fuxi/readable-verilog-fuxi-simulate-rtl/SKILL.md) | 区分厂商模型和行为对照；先查时钟、复位和模型绑定。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-fuxi/readable-verilog-fuxi-rtl-elaboration-analysis/SKILL.md) | 由 HPR 清单可解析性追到实际顶层和模块。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-fuxi/readable-verilog-fuxi-timing-methodology-checks/SKILL.md) | 比较时钟源与实数周期、HPR 分析角及报告范围。 |
| [工程移交与干净重建](../../skills/readable-verilog-fuxi/readable-verilog-fuxi-revision-control/SKILL.md) | 从 HPR 追到 AOC/SDC 和外部输入，码流格式转换只作下游动作。 |

### lattice

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-lattice/readable-verilog-lattice-spec-generator/SKILL.md) | 按工程选择 Diamond、Radiant、iCEcube2，分别核对接口与物理输入。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-lattice/readable-verilog-lattice-ip-configurator/SKILL.md) | 分别说明三套工具的 IP 配置与当前实现登记；ROM 自检只验证示例。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-lattice/readable-verilog-lattice-simulate-rtl/SKILL.md) | 分别说明向导或前端/后端导出的仿真输入。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-lattice/readable-verilog-lattice-rtl-elaboration-analysis/SKILL.md) | 按 LDF/RDF/所选前端核对实现与源成员。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-lattice/readable-verilog-lattice-timing-methodology-checks/SKILL.md) | 分别从 TRACE、post-route、iCEcube2 router/STA 取得对应证据。 |
| [网表调试探针配置与验证](../../skills/readable-verilog-lattice/readable-verilog-lattice-netlist-debug-insert/SKILL.md) | 确认 Diamond EDIF 或 Radiant Post-Synthesis，再判断位段缺失和资源；iCEcube2 说明适用范围。 |
| [工程移交与干净重建](../../skills/readable-verilog-lattice/readable-verilog-lattice-revision-control/SKILL.md) | 三套工程及后端分别复现；保留各自脚本和所需中间输入。 |

### libero

| 专题 | 核对结论及本次调整 |
|---|---|
| [设计规格编制与核对](../../skills/readable-verilog-libero/readable-verilog-libero-spec-generator/SKILL.md) | 将设计根、阶段关联和接口条件纳入规格。 |
| [IP 选择、配置与生成](../../skills/readable-verilog-libero/readable-verilog-libero-ip-configurator/SKILL.md) | 新增接受完整 VLNV 和参数列表的新建组件 Tcl；保留生成后父 SmartDesign 检查。 |
| [RTL 仿真与结果判定](../../skills/readable-verilog-libero/readable-verilog-libero-simulate-rtl/SKILL.md) | 区分预综合、结构网表及延迟标注的实际证据。 |
| [RTL 展开与绑定诊断](../../skills/readable-verilog-libero/readable-verilog-libero-rtl-elaboration-analysis/SKILL.md) | 区分 HDL 已导入、层次已建立与设计根已选择。 |
| [时序约束与路径覆盖检查](../../skills/readable-verilog-libero/readable-verilog-libero-timing-methodology-checks/SKILL.md) | 分别核实 max/min、工具关联、时钟行与实际路径。 |
| [网表调试探针配置与验证](../../skills/readable-verilog-libero/readable-verilog-libero-netlist-debug-insert/SKILL.md) | 保留后布局外部管脚映射、增量布线与编程界限，不套用片上采样深度。 |
| [工程移交与干净重建](../../skills/readable-verilog-libero/readable-verilog-libero-revision-control/SKILL.md) | 原生重放入口按请求选择综合、布线或时序验证，并读回同一阶段状态。 |

## 验证范围

- 在 PDS 原生环境中，同一通用入口生成不同模型的乘法器与 FIFO；整数参数低于模型下限时在生成前失败。FIFO 另行通过 XSim 满空边界、顺序读写及 ADS 综合验收。
- 其余新增厂商调用封装分开报告离线参数/读回检查和原生运行；Tcl 或 Python 测试替身只证明封装控制流。教学 profile、CWC 或报告片段不作为布局或板级证据。
- 每个专题的案例页及依赖都在本目录之内。完整性用相对链接检查、原文命令正反例、安装副本比较与 HDL 回归验证。
