---
name: readable-verilog-libero-rtl-elaboration-analysis
description: Trace the first synthesis or HDL elaboration error to the active source list, failing instance and module definition in Microchip Libero SoC.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · RTL 展开与绑定诊断

追踪 Libero SYNTHESIZE 阶段的根设计、组件生成与 HDL 展开问题。

## 输入与适用范围

收集 .prjx、当前设计根、SmartDesign/IP 生成状态、综合器源集与日志。

## 工程操作

1. 对照 import_files、build_design_hierarchy 和 set_root，区分文件已导入、层次已更新、所需根已选择三种状态。
2. 对错误父实例查真实模块声明、组件生成输出、宏和逻辑库；缺失设计源与缺失仿真模型分别记录。
3. 在工程副本设置 LIBERO_PROJECT，用本地综合 Tcl 重跑 SYNTHESIZE，读回阶段状态并核对首条诊断及成果。

## 分开定位导入、生成、层次和综合四项结果

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 导入 | 从项目 Tcl 或 GUI 确认 HDL 文件和外部链接存在，记录实际复制到项目内还是引用原位置。 | import_files 返回不表示其模块已成为正确根。 |
| 生成/层次 | 若父实例是 SmartDesign 或 Catalog 组件，检查生成 HDL 后是否 build_design_hierarchy，set_root 是否指向需要的实体。 | 只在测试模型中找到定义时不能用来修综合输入。 |
| 综合 | run_tool SYNTHESIZE 后从日志回到首个独立错误，记录父实例与正式声明。保持源清单和目标不变进行最小复验。 | get_tool_state 只说明工具状态，不能替代对源码行与根因的说明。 |

### 从第一条独立错误收敛到一处修正

若 HDL 已导入但工程仍没有顶层，核对层次构建操作与所选设计根。记录父实例的实际路径，检查生成组件能否从这一个根展开，并保存重跑后首条不同的诊断。

## 执行入口

- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。
- [run_synthesize.tcl](scripts/run_synthesize.tcl)：LIBERO_PROJECT 指向当前项目副本，用 Libero 重跑综合并读回状态。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/index_diagnostics.py <本轮日志>
```

## 验收与停止条件

返回设计根、组件/实例、源码位置、问题证据与实际复验阶段。

## 本技能示例

用 `$readable-verilog-libero-rtl-elaboration-analysis 读取当前 Libero 工程与活动根的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [Libero SoC Tcl Command Reference Guide](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/swdocs/libero/libero_soc_tcl_cmd_ref_ug_2025_1.pdf)
