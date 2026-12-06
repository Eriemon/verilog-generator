# 紫光同创 PDS 技能

## 按手头的证据选择入口

- 已有 IDF 时先用 IP 配置专题的离线参数对照；要验证 FIFO 满空边界与读数顺序，再使用同一专题的原生生成、仿真和综合入口。
- 只有 FIC 时先核对 unit 与位图；需要声称已插核时，还需本次 Device Map 的插入记录。布线时序结论由 RTR 专题单独核实。

## 独立专题

本目录是源码分组。安装后按下表中的名称直接调用各技能。每项的脚本、Tcl 与样例由所在子技能独立维护。

| 调用名称 | 任务 |
|---|---|
| [readable-verilog-pds-spec-generator](readable-verilog-pds-spec-generator/SKILL.md) | 从需求生成设计规格 |
| [readable-verilog-pds-simulate-rtl](readable-verilog-pds-simulate-rtl/SKILL.md) | 运行 RTL 仿真 |
| [readable-verilog-pds-revision-control](readable-verilog-pds-revision-control/SKILL.md) | 移交与重建 PDS 工程 |
| [readable-verilog-pds-rtl-elaboration-analysis](readable-verilog-pds-rtl-elaboration-analysis/SKILL.md) | 诊断 RTL 展开错误 |
| [readable-verilog-pds-timing-methodology-checks](readable-verilog-pds-timing-methodology-checks/SKILL.md) | 检查时钟约束与时序路径 |
| [readable-verilog-pds-ip-configurator](readable-verilog-pds-ip-configurator/SKILL.md) | 配置一个 IP 核 |
| [readable-verilog-pds-netlist-debug-insert](readable-verilog-pds-netlist-debug-insert/SKILL.md) | 在网表插入调试探针 |
| 由 PDS IP 生成可配置参考工程 | [readable-verilog-pds-ced-configurator](readable-verilog-pds-ced-configurator/SKILL.md) |
| PDS Block Editor 多模块与 IP 系统组装 | [readable-verilog-pds-ipi-assembler](readable-verilog-pds-ipi-assembler/SKILL.md) |
| PDS Fabric Debugger 触发、窗口与波形回读 | [readable-verilog-pds-hw-ila-debug](readable-verilog-pds-hw-ila-debug/SKILL.md) |
| PDS DVIO 与 JTAG Hub 在线探针操作 | [readable-verilog-pds-hw-vio-debug](readable-verilog-pds-hw-vio-debug/SKILL.md) |
| Logos2 HMIC_S 初始化与训练分段诊断 | [readable-verilog-pds-hw-ddrmc-debug](readable-verilog-pds-hw-ddrmc-debug/SKILL.md) |
| PDS HSST 通道 PRBS、环回与调试诊断 | [readable-verilog-pds-hw-gt-debug](readable-verilog-pds-hw-gt-debug/SKILL.md) |
| PDS PCIe 控制器训练、链路层与主机侧对照 | [readable-verilog-pds-hw-pcie-link-debug](readable-verilog-pds-hw-pcie-link-debug/SKILL.md) |
