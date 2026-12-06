# 京微齐力 Fuxi（福晞） 独立技能索引

## 按手头的证据选择入口

- 规格专题先核对 HPR 的目标和顶层，再用 `check_io_binding.py` 把 AOC 中的料号、封装脚、方向和 I/O 电平与板卡要求对照。
- 工程能综合但 PLL 输出不动时，查生成包装、检测器和仿真模型；能出 ACF 却测不到正确功能时，回到 AOC 和本次位流来源。

## 独立专题

按 Fuxi 工程的目标器件和实际源清单选择专题。Debugware 可手工例化，或通过 Debug Insert 从综合 AMV 自动插入；板上采集另查 Real Time Debug 专题。官方资料目录列出 Fuxi User Guide；具体批处理语法以工程自带脚本和已安装工具的帮助为准。

厂商目录只提供索引。每个子技能可单独复制、安装和调用，使用自身的脚本与示例。

| 专题 | 调用名称 |
|---|---|
| 设计规格 | [readable-verilog-fuxi-spec-generator](readable-verilog-fuxi-spec-generator/SKILL.md) |
| 单个 IP 配置 | [readable-verilog-fuxi-ip-configurator](readable-verilog-fuxi-ip-configurator/SKILL.md) |
| RTL 功能仿真 | [readable-verilog-fuxi-simulate-rtl](readable-verilog-fuxi-simulate-rtl/SKILL.md) |
| RTL 展开诊断 | [readable-verilog-fuxi-rtl-elaboration-analysis](readable-verilog-fuxi-rtl-elaboration-analysis/SKILL.md) |
| 时序约束检查 | [readable-verilog-fuxi-timing-methodology-checks](readable-verilog-fuxi-timing-methodology-checks/SKILL.md) |
| 工程移交与重建 | [readable-verilog-fuxi-revision-control](readable-verilog-fuxi-revision-control/SKILL.md) |

| Fuxi Debug Insert 在 AMV 网表自动添加调试核 | [readable-verilog-fuxi-netlist-debug-insert](readable-verilog-fuxi-netlist-debug-insert/SKILL.md) |
| Debugware Real Time Debug 在线触发与采样 | [readable-verilog-fuxi-hw-ila-debug](readable-verilog-fuxi-hw-ila-debug/SKILL.md) |
示例：`$readable-verilog-fuxi-simulate-rtl 用自带的 ROM 自检台核对连续读数。`
