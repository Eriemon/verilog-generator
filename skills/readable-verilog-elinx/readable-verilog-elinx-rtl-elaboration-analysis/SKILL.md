---
name: readable-verilog-elinx-rtl-elaboration-analysis
description: Locate eHiway eLinx synthesis and hierarchy failures by tracing the first diagnostic to its source files and netlist handoff.
metadata:
  version: "v1.0.0"
---

# 中科亿海微 eLinx · RTL 展开与绑定诊断

从 eLinx 综合和网表交接日志定位最先失败的设计层次。

## 输入与适用范围

取得原工程综合 Tcl、工具入口、源清单、设计顶层和本轮日志，区分正在诊断的生产者或消费者阶段。

## 工程操作

1. 从第一条独立诊断回到父实例和模块定义，核对宏、参数、IP 包装和源顺序。若实现端只报告缺网表，应先查综合退出状态。
2. 若错误出现在使用综合网表的模拟器，分别定位器件库、网表和测试台的编译或绑定阶段，避免把模型问题归因于 RTL 未读入。
3. 对采用 eLinx_synthesis -Q -c 的工程，使用本地驱动从原工作目录运行工程 Tcl，保存新的日志并检查脚本约定的网表。

## 定位生产者与消费者之间的第一处断点

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 综合 | 从本轮综合入口取得顶层和源顺序，检查实际打开的文件、宏与 IP 定义。 | 未产生新网表时先回查综合日志，不先修改布局设置。 |
| 网表消费 | 若日志来自后端或门级模拟器，核对输入网表身份、原语库与初始化数据路径。 | 缺标准单元模型和缺 RTL 源需用不同的证据定位。 |
| 复验 | 对适用工程从原工作目录运行综合 Tcl，保存新的 stdout/stderr 和约定输出；检查首次错误消失或发生变化。 | 脚本只能证明进程和文件条件；设计输入是否正确仍须看本轮日志。 |

### 从第一条独立错误收敛到一处修正

把诊断归属到产生它的可执行程序，特别区分 RTL 编译、VQM 交接和测试台展开。若后端找不到模块，用该后端的实际输入清单核对 VQM 顶层；不要从更晚的布局消息反推 RTL 语法错误。

## 执行入口

- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。
- [run_synthesis.py](scripts/run_synthesis.py)：在工程要求的工作目录调用原生综合 Tcl，记录进程状态并要求生成该次的新网表。

命令形式（以实际工程输入替换占位符）：

```text
python <本技能>/scripts/run_synthesis.py <综合.tcl> <预期网表> --log <新日志>
```

## 验收与停止条件

交付首错、阶段、层次与最小复验。缺少产生错误时的真正源码或日志时，注明哪些解释仍为推断。

## 本技能示例

用 `$readable-verilog-elinx-rtl-elaboration-analysis 读取当前 eLinx 工程的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [亿灵思官方产品说明](https://www.ehiway.cn/pro/PMcAtVVDUh.html)
