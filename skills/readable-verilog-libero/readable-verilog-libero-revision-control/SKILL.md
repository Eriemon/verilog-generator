---
name: readable-verilog-libero-revision-control
description: Recreate a Libero SoC project from controlled Tcl, IP and constraint inputs and verify the requested design-flow stage and its outputs.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 工程移交与干净重建

从可维护的 Libero SoC 源与项目设置重新创建工程并验证指定构建阶段。

## 输入与适用范围

取得系列、器件、封装、速度级、设计根、SmartDesign/IP 配置、阶段关联与目标产物。识别导入文件和链接到项目外部的文件。

## 工程操作

1. 追踪工程 Tcl 的 source、IP 参数、初始化文件、SDC、PDC 及 organize_tool_files 关联。可生成组件保留原配置与生成顺序，防止忽略规则误排手写输入。
2. 在空目录重放建项 Tcl，先生成底层组件和 SmartDesign，再重建 hierarchy、选择根，恢复约束关联。对已恢复的 .prjx 用 Libero 脚本运行用户指定的阶段。
3. 核对 get_tool_state、本轮产生的报告与产物，分别证明综合、布局或时序验证完成。编程文件导出和实际写板单独验收。

## 从干净副本证明哪些步骤真正被重跑

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 工程重建 | 追踪顶层 Tcl 的 source、系列/器件/封装参数、新建工程位置和阶段选项，保留外部导入文件与工具生成件的边界。 | 含清理、编程或写外部设备的入口先分离用户实际要求的终点。 |
| 组件重建 | 按底层 IP 到上层 SmartDesign 恢复配置与初始化文件，重新生成并 build_design_hierarchy，读回 set_root 和实际源集。 | 上层仍引用旧组件时不要直接使用旧 .prjx 的状态作证。 |
| 实现 | 恢复 PDC/SDC 的工具关联，再按需要运行指定阶段和 get_tool_state，检查新报告、网表或编程文件。 | 输入摘要、工程目标与报告角不相符时只列差异，不宣称等价。 |

### 证明可重建，而不只是可复制

在独立目录执行移交 Tcl，记录生成根和每个阶段的状态。复现时序需要此次 Verify Timing 的结束状态和对应报告；若重放只到综合，就把那个阶段的产物与基准对照。

## 执行入口

- [run_placeroute.tcl](scripts/run_placeroute.tcl)：LIBERO_PROJECT 指向已恢复的 .prjx；默认 PLACEROUTE，可用 LIBERO_REBUILD_STAGE 选择 SYNTHESIZE 或 VERIFYTIMING。
- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
libero SCRIPT:<本技能>/scripts/run_placeroute.tcl
```

## 验收与停止条件

交付完整输入及生成次序、执行目录和同阶段比对。若只有一份报告更新或工程根不同，保留未复现结论。

## 本技能示例

用 `$readable-verilog-libero-revision-control 把当前 Libero 工程与活动根移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [Libero SoC Tcl Command Reference Guide](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/swdocs/libero/libero_soc_tcl_cmd_ref_ug_2025_1.pdf)
- [Libero SoC 官方帮助](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/index.html)
