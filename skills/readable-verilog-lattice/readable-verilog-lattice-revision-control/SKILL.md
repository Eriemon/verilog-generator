---
name: readable-verilog-lattice-revision-control
description: Reproduce a Diamond, Radiant or iCEcube2 build from controlled project inputs and compare the requested synthesis, routing or export result.
metadata:
  version: "v1.0.0"
---

# Lattice · 工程移交与干净重建

从受控源重建 Lattice 工程，分别按 Diamond、Radiant 或 iCEcube2 的阶段验收。

## 输入与适用范围

固定软件、完整料号、顶层、implementation/综合器及交付终点。确定生成 IP、约束与工程相对路径的基准。

## 工程操作

1. Diamond 恢复 LDF、策略、LPF 与 IPexpress 输入；Radiant 恢复 RDF 中所选实现的 Source、IPX 和 PDC/SDC；iCEcube2 要恢复综合前端工程、其输入与后端约束，不能把旧 EDIF 当作可再生源码。
2. Diamond 用 diamondc、Radiant 用 radiantc 重放各自的工程 Tcl。iCEcube2 先运行工程所选前端，再把新 EDIF、器件/封装、顶层和后端选项交给工程配套流程。
3. 分别核查综合/映射、布线和按器件执行的导出步骤。比较同一活动实现中的报告和目标文件；只要求 PAR 时停在布线结果。

## 移交一套前端和后端都能重放的工程

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| Diamond | 固定 LDF、策略、IPexpress 输入、LPF 和原 Tcl，分别检查 Synthesis/Translate/Map/PAR 及相应导出任务。 | 完成 PAR 而没有本轮 Bitgen/Jedecgen 时只交付布线。 |
| Radiant | 收齐当前 RDF 实现的 Source、IPX、约束和策略；重开实现核对生成顶层，保留下游项目对上游 Propel 输出的引用。 | 引用了生成件却未提供上游再生输入时判缺件。 |
| iCEcube2 | 先恢复前端源并生成 EDIF，再把文件基名、器件/封装、PCF 及时序输入交给后端。 | 只从旧 sbt 输出拷贝位流不构成重建，记录本轮 router 和 bitmap 结果。 |

### 证明可重建，而不只是可复制

把活动实现的工程、IP 配置、物理和时序约束保留在同一移交清单。若交付条件是可编程文件，需在对应流程运行到生成阶段；布线完成及其报告只能证明较早的里程碑。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $buildScript -Pattern 'prj_run|run_sbt_backend_auto|Bitgen|Jedecgen'
```

## 执行入口

- [diamond_par.tcl](scripts/diamond_par.tcl)：在 diamond 工程的工作目录设置 EDA_PROJECT 和 EDA_IMPL，调用当前实现的布局布线阶段。
- [radiant_par.tcl](scripts/radiant_par.tcl)：在 radiant 工程的工作目录设置 EDA_PROJECT 和 EDA_IMPL，调用当前实现的布局布线阶段。
- [icecube2_backend.tcl](scripts/icecube2_backend.tcl)：在已生成 EDIF 的工程目录设置 SBT_DIR，传入当前器件、封装、顶层和完整后端选项。
- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
diamondc <本技能>/scripts/diamond_par.tcl
```

## 验收与停止条件

给出原工程、干净副本、使用的实现与阶段、输入摘要及产物差异。编程文件与板上执行另列。

## 本技能示例

用 `$readable-verilog-lattice-revision-control 把当前 Radiant 工程及其活动实现移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [Diamond / Radiant 构建脚本应用笔记](https://www.latticesemi.com/api/document/download?id=54075)
- [iCEcube2 用户指南：命令行与后端 Tcl](https://www.latticesemi.com/api/document/download?id=50165#page=178)
