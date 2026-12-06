# Lattice（Diamond、Radiant、iCEcube2） 独立技能索引

## 按手头的证据选择入口

- 现有 `.rdf` 工程可在展开诊断专题按 implementation 查实际声明的源；`.ldf` 和 iCEcube2 前端工程分别使用自身入口。
- 看到 PAR 完成但没有交付文件时查工程重建专题，区分 Diamond/Radiant 的导出任务与 iCEcube2 的 bitmap 输出。

## 独立专题

先用工程文件选择流程：Diamond 通常为 `.ldf`，Radiant 为 `.rdf`，iCEcube2 可见 `*_sbt.project`。三者同属本组，各专题内分别说明工具入口；Reveal 网表插核只覆盖有对应流程的 Diamond 和 Radiant。

厂商目录只提供索引。每个子技能可单独复制、安装和调用，使用自身的脚本与示例。

| 专题 | 调用名称 |
|---|---|
| 设计规格 | [readable-verilog-lattice-spec-generator](readable-verilog-lattice-spec-generator/SKILL.md) |
| 单个 IP 配置 | [readable-verilog-lattice-ip-configurator](readable-verilog-lattice-ip-configurator/SKILL.md) |
| RTL 功能仿真 | [readable-verilog-lattice-simulate-rtl](readable-verilog-lattice-simulate-rtl/SKILL.md) |
| RTL 展开诊断 | [readable-verilog-lattice-rtl-elaboration-analysis](readable-verilog-lattice-rtl-elaboration-analysis/SKILL.md) |
| 时序约束检查 | [readable-verilog-lattice-timing-methodology-checks](readable-verilog-lattice-timing-methodology-checks/SKILL.md) |
| 工程移交与重建 | [readable-verilog-lattice-revision-control](readable-verilog-lattice-revision-control/SKILL.md) |
| 实现网表调试探针 | [readable-verilog-lattice-netlist-debug-insert](readable-verilog-lattice-netlist-debug-insert/SKILL.md) |

| Lattice Propel 可配置模板工程 | [readable-verilog-lattice-ced-configurator](readable-verilog-lattice-ced-configurator/SKILL.md) |
| Propel Builder 系统集成与地址连接 | [readable-verilog-lattice-ipi-assembler](readable-verilog-lattice-ipi-assembler/SKILL.md) |
| Radiant LSE RTL DRC 与 Diamond 设计规则审查 | [readable-verilog-lattice-rtl-lint](readable-verilog-lattice-rtl-lint/SKILL.md) |
| Reveal Analyzer 板上触发与回读 | [readable-verilog-lattice-hw-ila-debug](readable-verilog-lattice-hw-ila-debug/SKILL.md) |
| Reveal Controller 的虚拟开关与虚拟 LED | [readable-verilog-lattice-hw-vio-debug](readable-verilog-lattice-hw-vio-debug/SKILL.md) |
| Lattice LPDDR4 训练与校准裕量分析 | [readable-verilog-lattice-hw-ddrmc-debug](readable-verilog-lattice-hw-ddrmc-debug/SKILL.md) |
| Lattice SerDes 眼图与误码测量 | [readable-verilog-lattice-hw-gt-debug](readable-verilog-lattice-hw-gt-debug/SKILL.md) |
| Lattice PCIe 示例设计与实际端点链路诊断 | [readable-verilog-lattice-hw-pcie-link-debug](readable-verilog-lattice-hw-pcie-link-debug/SKILL.md) |
示例：`$readable-verilog-lattice-simulate-rtl 用自带的 ROM 自检台核对连续读数。`
