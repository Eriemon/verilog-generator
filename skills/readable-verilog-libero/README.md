# Microchip / Microsemi Libero SoC 独立技能索引

## 按手头的证据选择入口

- 工程已导入 SDC，但不确定时序分析是否采用：SmartTime 专题从 max、min 两份 CSV 分别定位命名时钟，再核对周期与裕量。
- 只准备规划调试时，探针专题先检查网名、合法空闲管脚和冲突；增量布线及板上重新编程是另一步。

## 独立专题

按 Libero 工程的目标器件、活动设计根和用户要求的结束阶段选择专题。SmartDebug 探针专题针对支持 Probe Insertion 的器件，检查布局后网表到外部 I/O 的映射。

厂商目录只提供索引。每个子技能可单独复制、安装和调用，使用自身的脚本与示例。

| 专题 | 调用名称 |
|---|---|
| 设计规格 | [readable-verilog-libero-spec-generator](readable-verilog-libero-spec-generator/SKILL.md) |
| 单个 IP 配置 | [readable-verilog-libero-ip-configurator](readable-verilog-libero-ip-configurator/SKILL.md) |
| RTL 功能仿真 | [readable-verilog-libero-simulate-rtl](readable-verilog-libero-simulate-rtl/SKILL.md) |
| RTL 展开诊断 | [readable-verilog-libero-rtl-elaboration-analysis](readable-verilog-libero-rtl-elaboration-analysis/SKILL.md) |
| 时序约束检查 | [readable-verilog-libero-timing-methodology-checks](readable-verilog-libero-timing-methodology-checks/SKILL.md) |
| 工程移交与重建 | [readable-verilog-libero-revision-control](readable-verilog-libero-revision-control/SKILL.md) |
| 实现网表调试探针 | [readable-verilog-libero-netlist-debug-insert](readable-verilog-libero-netlist-debug-insert/SKILL.md) |

| PolarFire SoC 参考设计的变体配置与生成 | [readable-verilog-libero-ced-configurator](readable-verilog-libero-ced-configurator/SKILL.md) |
| Libero SmartDesign 多 IP 组装与系统验收 | [readable-verilog-libero-ipi-assembler](readable-verilog-libero-ipi-assembler/SKILL.md) |
| Libero Identify 片上逻辑分析采集 | [readable-verilog-libero-hw-ila-debug](readable-verilog-libero-hw-ila-debug/SKILL.md) |
| SmartDebug Active Probe 的寄存器读回与单次写入 | [readable-verilog-libero-hw-vio-debug](readable-verilog-libero-hw-vio-debug/SKILL.md) |
| PolarFire SoC DDR 与 fabric DDR 训练分析 | [readable-verilog-libero-hw-ddrmc-debug](readable-verilog-libero-hw-ddrmc-debug/SKILL.md) |
| SmartDebug SmartBERT 误码与 Eye Monitor | [readable-verilog-libero-hw-gt-debug](readable-verilog-libero-hw-gt-debug/SKILL.md) |
| PolarFire PCIe 在 SmartDebug 中的训练与链路核查 | [readable-verilog-libero-hw-pcie-link-debug](readable-verilog-libero-hw-pcie-link-debug/SKILL.md) |
示例：`$readable-verilog-libero-simulate-rtl 用自带的 ROM 自检台核对连续读数。`
