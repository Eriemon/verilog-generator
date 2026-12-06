---
name: readable-verilog-gowin-rtl-elaboration-analysis
description: Diagnose GowinSynthesis parsing, module binding and port errors using the enabled source files and the first synthesis diagnostic.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · RTL 展开与绑定诊断

诊断 Gowin 工程的解析、参数、端口和层次绑定问题，并验证最小修正。

## 输入与适用范围

取得活动 GPRJ 或 Tcl、实际综合器、设计根和该轮首个失败日志，保留原消息编号。

## 工程操作

1. 对比启用的 FileList、文件类型、包含目录和命令行读入记录。定位出错实例的父模块、参数及正式端口，核对是否使用旧包装或仿真替身。
2. 按解析、展开和后端区分错误，只有源定义和实际绑定同时支持时才给出代码修正。
3. 复跑时在工程目录设置 GOWIN_PROJECT，使用 gw_sh 和本技能综合脚本。比较修改前后同一条诊断及其上下文。

## 区分路径存在、文件启用和正确定义

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 清单 | 按 FileList 中 path/type/enable 与实际 add_file/include_path 对照，注意生成包装、头文件、测试源三者用途。 | 禁用条目即使在磁盘上存在也不能解决当前综合的绑定。 |
| 声明 | 查父实例参数、module 声明、库及宏分支。对使用不同配置的旧包装，直接比较本次实际读取路径和正式端口。 | 缺宏常导致后续一批未定义模块，先处理最早可独立解释的解析错误。 |
| 重跑 | 指定原 GPRJ 和同一综合器执行 run syn，保留原始编号、错误位置、修正内容与重新生成的综合结果。 | 修正后只用第三方工具展开通过时，仍将原生阶段列为未复验。 |

### 从第一条独立错误收敛到一处修正

在 GPRJ 中分别找模块的文件条目和启用标志，要求工具日志显示读取同一文件。若旧包装被禁用却仍有绑定错误，检查命令行源清单是否又把它引入同一工作库。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath $projectFile
$p.Project.FileList.File | Select-Object path,type,enable
```

## 执行入口

- [check_active_sources.py](scripts/check_active_sources.py)：只读检查 GPRJ 中显式启用的文件与指定源项。
- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。
- [synthesize_project.tcl](scripts/synthesize_project.tcl)：将 GOWIN_PROJECT 指向工程文件，从工程工作目录在 gw_sh 中执行。

命令形式（以实际工程输入替换占位符）：

```text
gw_sh <本技能>/scripts/synthesize_project.tcl
```

## 验收与停止条件

输出诊断原文、实际源码位置、根因依据和复跑状态；单独检索到模块名不代表本轮综合已读入。

## 本技能示例

用 `$readable-verilog-gowin-rtl-elaboration-analysis 读取当前 .gprj 工程的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [SUG937 软件用户消息帮助](https://cdn.gowinsemi.com.cn/SUG937.pdf)
- [SUG550 GowinSynthesis 用户指南](https://cdn.gowinsemi.com.cn/SUG550.pdf)
