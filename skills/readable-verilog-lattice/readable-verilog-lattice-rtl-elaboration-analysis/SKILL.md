---
name: readable-verilog-lattice-rtl-elaboration-analysis
description: Trace the first synthesis or HDL elaboration error to the active source list, failing instance and module definition in Lattice Diamond, Radiant or iCEcube2.
metadata:
  version: "v1.0.0"
---

# Lattice · RTL 展开与绑定诊断

按所用工具的综合或展开日志诊断 Lattice HDL 源集、模块与参数绑定。

## 输入与适用范围

读取原工程、implementation 和综合前端。先确定报错来自 Diamond、Radiant 还是 iCEcube2。

## 工程操作

1. Diamond 用 LDF 中的活动实现和 diamondc 重放 Synthesis；Radiant 用 RDF 中具名的 Implementation/Source 和 radiantc；iCEcube2 从所选 LSE 或 Synplify 的工程文件和日志入手。
2. 记录第一条独立错误与源码行，沿父实例追到当前选中的定义、宏、生成 IP 和包含文件。后端未找到 EDIF 时先回查生产它的综合任务。
3. 保持原顶层、器件及前端复跑。只要仅修改源集就能消除错误，保留该事实，不同时改动 RTL。

## 确认错误来自哪套前端的哪一个实现

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| Diamond | 打开 LDF，核对 implementation、顶层及所选综合器的源文件与日志。 | 查得到 HDL 文件不代表所选 implementation 启用了它。 |
| Radiant | 从 RDF 指定的 Implementation/Source 核实文件声明与实际存在；包含 IPX 时追生成输出、包含目录和模块名。 | 其他实现中出现同名 Source 时，不能算作当前源集已经正确。 |
| iCEcube2 | 先查 LSE 或 Synplify 产生 EDIF 的阶段，再检查后端 Tcl 使用的基名和器件/封装。 | 后端报缺网表应回溯前端返回码，再决定是路径错误还是展开失败。 |

### 从第一条独立错误收敛到一处修正

先用 LDF 或 RDF 确定活动 implementation 及参与综合的文件；iCEcube2 另看实际综合前端工程。若源文件位于项目树但当前实现排除了它，报告这个选择差异，并重跑同一前端进行确认。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$rdf = Get-Content -Raw -LiteralPath $rdfFile
$rdf.RadiantProject.Implementation | ForEach-Object { $_.title; $_.Options.def_top; $_.Source.name }
```

## 执行入口

- [check_radiant_source.py](scripts/check_radiant_source.py)：从指定 RDF implementation 读取精确 Source 名称并核对实际文件。
- [diamond_synthesis.tcl](scripts/diamond_synthesis.tcl)：在 diamond 工程的工作目录设置 EDA_PROJECT 和 EDA_IMPL，调用当前实现的综合阶段。
- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。
- [radiant_synthesis.tcl](scripts/radiant_synthesis.tcl)：在 radiant 工程的工作目录设置 EDA_PROJECT 和 EDA_IMPL，调用当前实现的综合阶段。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_radiant_source.py <工程.rdf> --impl <实现> --source <声明路径>
```

## 验收与停止条件

交付实际实现、源清单、首错及修正前后结果。

## 本技能示例

用 `$readable-verilog-lattice-rtl-elaboration-analysis 读取当前 Radiant 工程及其活动实现的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [Diamond / Radiant 构建脚本应用笔记](https://www.latticesemi.com/api/document/download?id=54075)
- [iCEcube2 用户指南：命令行与后端 Tcl](https://www.latticesemi.com/api/document/download?id=50165#page=178)
