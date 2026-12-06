---
name: readable-verilog-td-rtl-elaboration-analysis
description: Trace the first Anlogic TangDynasty HDL parsing or hierarchy error to the active source set, module definition or instance.
metadata:
  version: "v1.0.0"
---

# 安路 TD · RTL 展开与绑定诊断

从 TD 原始日志定位 HDL 解析、模块绑定和顶层展开错误。

## 输入与适用范围

从首次失败的读取或展开阶段取得实际顶层、源集、宏、包含目录、实例与器件信息。只有后端日志时先找生成其输入的阶段。

## 工程操作

1. 区分直接语法错误、缺少定义、重复声明、参数覆盖与端口不匹配。打开消息指向的源行和父实例，再追到本轮读入的正式声明。
2. 按 .al 或导出 Tcl 的活动文件与运行目录解析路径，特别检查 IP 包装、宏分支和仅加入仿真的文件。
3. 需要复现时在 TD Tcl 会话设置 td_database、td_package、td_project、td_top，source 本技能的展开脚本，并核对原始日志。

## 用同一次 Compile 的文件清单解释第一条错误

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 固定输入 | 先取被使用的数据库、封装、.al、TOP_MODULE 与 Tcl 运行目录。Source_Files 中直接文本路径和带 FileInfo 的路径分别按实际布局读取。 | 读取不到器件库先修环境，不能把后续未定义模块都报成 RTL 缺陷。 |
| 定位声明 | 从日志行进入父模块的实例，沿模块名与参数化分支查实际声明。核对 UsedInSyn、CompileOrder、宏及生成包装的路径。 | 仓库搜索到声明而本轮未读入时，优先修源集；读入了错误的同名定义时保留两条路径。 |
| 最小复验 | 只改变已定位的一项，再用同一 td_top 与展开 Tcl 运行；报告原始诊断是否消失、有无新的独立错误。 | 未复跑的修正只能作为建议，不能写成完成综合。 |

### 从第一条独立错误收敛到一处修正

如果磁盘中确有未解析子模块，先在 AL 的活动文件中找定义，再在本轮综合日志中找读取该文件的记录。两处都命中时继续核对宏条件和父实例名，仅凭文件名无法定位这类故障。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```tcl
set td_database $project_database
set td_package $project_package
set td_project $project_file
set td_top $design_root
source $elaboration_script
```

## 执行入口

- [elaborate_project.tcl](scripts/elaborate_project.tcl)：在 TD Tcl 中先设置 td_database、td_package、td_project、td_top，再从工程工作目录加载脚本。
- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。

命令形式（以实际工程输入替换占位符）：

```tcl
source <本技能>/scripts/elaborate_project.tcl
```

## 验收与停止条件

交付首个独立根因和级联错误的关系；修复后用同一顶层、器件和文件顺序重跑，记录最早仍存在的问题。

## 本技能示例

用 `$readable-verilog-td-rtl-elaboration-analysis 读取当前 .al 工程的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [SWUG105 Tcl 命令手册入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG105)
- [SWUG106 综合与 HDL 编码指南入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG106)
