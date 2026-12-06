# 高云云源（Gowin EDA） 独立技能索引

## 按手头的证据选择入口

- `src` 中有模块而综合报缺失：展开诊断专题可从 `.gprj` 同时查看 `enable`、文件类型与实际存在性。
- 位流可生成但 PSRAM 读写一侧不稳：时序专题按总线位分别核对输入与输出的 min/max；观测内部信号时再选择 GAO 专题。

## 查找独立技能

按任务直接调用下列技能。每个名称对应一个可单独复制和使用的技能目录，脚本与示例在该技能内部。当前入口只提供名称索引。

| 任务 | 调用名称 |
|---|---|
| 设计规格 | [$readable-verilog-gowin-spec-generator](readable-verilog-gowin-spec-generator/SKILL.md) |
| 配置单个 IP | [$readable-verilog-gowin-ip-configurator](readable-verilog-gowin-ip-configurator/SKILL.md) |
| RTL 功能仿真 | [$readable-verilog-gowin-simulate-rtl](readable-verilog-gowin-simulate-rtl/SKILL.md) |
| RTL 展开诊断 | [$readable-verilog-gowin-rtl-elaboration-analysis](readable-verilog-gowin-rtl-elaboration-analysis/SKILL.md) |
| 时序约束方法检查 | [$readable-verilog-gowin-timing-methodology-checks](readable-verilog-gowin-timing-methodology-checks/SKILL.md) |
| 综合网表调试插核 | [$readable-verilog-gowin-netlist-debug-insert](readable-verilog-gowin-netlist-debug-insert/SKILL.md) |
| 工程移交与重建 | [$readable-verilog-gowin-revision-control](readable-verilog-gowin-revision-control/SKILL.md) |

| PicoRV32 可配置参考设计的选择与实例化 | [readable-verilog-gowin-ced-configurator](readable-verilog-gowin-ced-configurator/SKILL.md) |
| Gowin Analyzer Oscilloscope 在线采集 | [readable-verilog-gowin-hw-ila-debug](readable-verilog-gowin-hw-ila-debug/SKILL.md) |
| GVIO 虚拟输入输出的读取与受控驱动 | [readable-verilog-gowin-hw-vio-debug](readable-verilog-gowin-hw-vio-debug/SKILL.md) |
| Gowin DDR3 初始化校准与用户通路诊断 | [readable-verilog-gowin-hw-ddrmc-debug](readable-verilog-gowin-hw-ddrmc-debug/SKILL.md) |
| GW5AT SerDes 链路、误码与通道评估 | [readable-verilog-gowin-hw-gt-debug](readable-verilog-gowin-hw-gt-debug/SKILL.md) |
| Gowin PCI Express Controller 链路诊断 | [readable-verilog-gowin-hw-pcie-link-debug](readable-verilog-gowin-hw-pcie-link-debug/SKILL.md) |
例如：`$readable-verilog-gowin-simulate-rtl 运行自带的同步 ROM 仿真，并报告四个地址的读数和保持检查结果。`
