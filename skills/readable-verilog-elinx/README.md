# 中科亿海微亿灵思（eLinx） 独立技能索引

## 按手头的证据选择入口

- VQM 未生成时先查展开诊断；VQM 已有但模型无法绑定时查仿真专题中的原语库、工作目录与标签。
- 日志出现 PASS 但用例不明时，仿真专题可用 `check_simulation_marker.py` 核对目标标签与实际退出码；仅有载荷检查不能证明 STA 收敛。

## 查找独立技能

按任务直接调用下列技能。每个名称对应一个可单独复制和使用的技能目录，脚本与示例在该技能内部。当前入口只提供名称索引。

| 任务 | 调用名称 |
|---|---|
| 设计规格 | [$readable-verilog-elinx-spec-generator](readable-verilog-elinx-spec-generator/SKILL.md) |
| 配置单个 IP | [$readable-verilog-elinx-ip-configurator](readable-verilog-elinx-ip-configurator/SKILL.md) |
| RTL 功能仿真 | [$readable-verilog-elinx-simulate-rtl](readable-verilog-elinx-simulate-rtl/SKILL.md) |
| RTL 展开诊断 | [$readable-verilog-elinx-rtl-elaboration-analysis](readable-verilog-elinx-rtl-elaboration-analysis/SKILL.md) |
| 时序约束方法检查 | [$readable-verilog-elinx-timing-methodology-checks](readable-verilog-elinx-timing-methodology-checks/SKILL.md) |
| 工程移交与重建 | [$readable-verilog-elinx-revision-control](readable-verilog-elinx-revision-control/SKILL.md) |

| 亿灵思 Bitprobe 板上逻辑捕获 | [readable-verilog-elinx-hw-ila-debug](readable-verilog-elinx-hw-ila-debug/SKILL.md) |
例如：`$readable-verilog-elinx-simulate-rtl 运行自带的同步 ROM 仿真，并报告四个地址的读数和保持检查结果。`
