# 安路 TangDynasty（TD） 独立技能索引

## 按手头的证据选择入口

- `.al` 与顶层名不同，先用规格专题核对 `TOP_MODULE/MODULE`；日志已报未定义模块时，转展开诊断核对本轮源清单。
- `.ipc` 的深度、位宽与请求不一致，运行 IP 配置专题的 `check_bram_geometry.py`。几何一致但读数晚一拍时，带上寄存设置和生成模型进入仿真专题。

## 查找独立技能

按任务直接调用下列技能。每个名称对应一个可单独复制和使用的技能目录，脚本与示例在该技能内部。当前入口只提供名称索引。

| 任务 | 调用名称 |
|---|---|
| 设计规格 | [$readable-verilog-td-spec-generator](readable-verilog-td-spec-generator/SKILL.md) |
| 配置单个 IP | [$readable-verilog-td-ip-configurator](readable-verilog-td-ip-configurator/SKILL.md) |
| RTL 功能仿真 | [$readable-verilog-td-simulate-rtl](readable-verilog-td-simulate-rtl/SKILL.md) |
| RTL 展开诊断 | [$readable-verilog-td-rtl-elaboration-analysis](readable-verilog-td-rtl-elaboration-analysis/SKILL.md) |
| 时序约束方法检查 | [$readable-verilog-td-timing-methodology-checks](readable-verilog-td-timing-methodology-checks/SKILL.md) |
| 综合网表调试插核 | [$readable-verilog-td-netlist-debug-insert](readable-verilog-td-netlist-debug-insert/SKILL.md) |
| 工程移交与重建 | [$readable-verilog-td-revision-control](readable-verilog-td-revision-control/SKILL.md) |

| ChipWatcher 板上触发与采集 | [readable-verilog-td-hw-ila-debug](readable-verilog-td-hw-ila-debug/SKILL.md) |
| DDR3 控制器上板初始化与读写核查 | [readable-verilog-td-hw-ddrmc-debug](readable-verilog-td-hw-ddrmc-debug/SKILL.md) |
| PH 系列 SERDES 通道与 PRBS 误码诊断 | [readable-verilog-td-hw-gt-debug](readable-verilog-td-hw-gt-debug/SKILL.md) |
| PH 系列 PCIe 链路训练与协商状态 | [readable-verilog-td-hw-pcie-link-debug](readable-verilog-td-hw-pcie-link-debug/SKILL.md) |
例如：`$readable-verilog-td-simulate-rtl 运行自带的同步 ROM 仿真，并报告四个地址的读数和保持检查结果。`
