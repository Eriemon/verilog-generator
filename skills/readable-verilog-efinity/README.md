# 易灵思 Efinix · Efinity 独立技能索引

## 按手头的证据选择入口

- 同名 XML 或顶层对应多个器件：规格专题可用 `check_project_target.py` 核对 family、device 与 fabric 顶层。
- `map` 找不到 RAM 时先查文件清单中的 `.f` 引用；`sta_tclsh` 有报告但缺域时再查接口约束和合并后的 SDC。

## 独立专题

按任务直接调用表中的完整技能名。每个子目录可以单独复制，运行所需的自有脚本、示例和判定条件都在对应目录中。

| 调用名称 | 任务 |
|---|---|
| [readable-verilog-efinity-spec-generator](readable-verilog-efinity-spec-generator/SKILL.md) | 设计规格 |
| [readable-verilog-efinity-ip-configurator](readable-verilog-efinity-ip-configurator/SKILL.md) | 单个 IP 配置 |
| [readable-verilog-efinity-simulate-rtl](readable-verilog-efinity-simulate-rtl/SKILL.md) | RTL 功能仿真 |
| [readable-verilog-efinity-rtl-elaboration-analysis](readable-verilog-efinity-rtl-elaboration-analysis/SKILL.md) | RTL 展开诊断 |
| [readable-verilog-efinity-timing-methodology-checks](readable-verilog-efinity-timing-methodology-checks/SKILL.md) | 时序约束与覆盖检查 |
| [readable-verilog-efinity-netlist-debug-insert](readable-verilog-efinity-netlist-debug-insert/SKILL.md) | 综合网表调试插核 |
| [readable-verilog-efinity-revision-control](readable-verilog-efinity-revision-control/SKILL.md) | 工程移交与重建 |

| Efinity IP 配套可配置板级示例生成 | [readable-verilog-efinity-ced-configurator](readable-verilog-efinity-ced-configurator/SKILL.md) |
| Efinity Debugger 逻辑分析核在线采样 | [readable-verilog-efinity-hw-ila-debug](readable-verilog-efinity-hw-ila-debug/SKILL.md) |
| Efinity Virtual I/O 观察与驱动 | [readable-verilog-efinity-hw-vio-debug](readable-verilog-efinity-hw-vio-debug/SKILL.md) |
| Efinix DDR 校准、训练日志与读写验证 | [readable-verilog-efinity-hw-ddrmc-debug](readable-verilog-efinity-hw-ddrmc-debug/SKILL.md) |
| Efinity Transceiver Debugger 通道与眼图诊断 | [readable-verilog-efinity-hw-gt-debug](readable-verilog-efinity-hw-gt-debug/SKILL.md) |
| Efinity PCIe PHY 与链路训练状态诊断 | [readable-verilog-efinity-hw-pcie-link-debug](readable-verilog-efinity-hw-pcie-link-debug/SKILL.md) |
例如：`$readable-verilog-efinity-simulate-rtl 运行自带 ROM 自检台，并报告第一次出错的地址和数据。`
