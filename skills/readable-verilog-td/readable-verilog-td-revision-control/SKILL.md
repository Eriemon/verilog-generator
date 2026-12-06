---
name: readable-verilog-td-revision-control
description: Inventory and rebuild an Anlogic TangDynasty project from clean inputs, including IP initialization and synthesis and implementation Tcl.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 工程移交与干净重建

从受控输入在干净目录重建 TD 工程，并证明达到请求的最后阶段。

## 输入与适用范围

固定基准 .al、器件/封装、设计根与运行策略，确定目标是展开、综合、布线还是位流。已有报告时记录阶段及基准产物。

## 工程操作

1. 沿活动 HDL 列表与 ADC、SDC、IPC 追踪直接和间接依赖。生成包装若可再生就记录配置、模型和再生入口；不能再生的网表随包保留。初始化文件按其消费阶段的工作目录解析。
2. 从成功的工程导出对应 flow Tcl，审阅 source、cd、约束加载和输出复制动作。将手写输入与工具输出区分开；使用 Git 的工程对必要输入运行 git ls-files，并用 git check-ignore -v 检查疑似被误排除的文件。
3. 在空副本依次恢复 IP、工程和各阶段。从 TD Tcl 会话执行 source，最后检查目标顶层、阶段结束标记及新产物。

## 按消费阶段验证输入是否完整

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 直接输入 | 记录活动 .al 中的工程名、器件和顶层；分别按 syn 与 P&R 使用标志检查相对引用，移交根可能位于工程目录之上。 | 只复制 .al 所在目录时，../ 指向的受控设计源会丢失。 |
| 间接输入 | 追 IPC 引用的初始化文件、生成器输入、编译期头文件与读取它们的工作目录；区分可重生的文件和无再生来源的必需网表。 | Git 忽略一整个 IP 子目录前，先用受控输入清单与检出副本交叉核对。 |
| 阶段交接 | 把导出的综合脚本、物理实现脚本及复制输出动作分开，记录各自 cwd、完成日志和新产物。 | 若原始位流已生成而分发副本缺失，应报告复制或路径错误，保留已完成的实现结果。 |

### 证明可重建，而不只是可复制

从 AL 直接引用开始列出源、ADC/SDC 及 IPC，继续展开头文件与初始化数据的相对路径。重放导出 Tcl 时说明工作目录，比较读入的实际路径和当前阶段的输出，能启动 GUI 只验证了工程入口。

## 执行入口

- [check_replay_inputs.py](scripts/check_replay_inputs.py)：在复制或重放前，从 .al 按阶段枚举直接输入，核对移交根能否解析这些路径。使用 `python scripts/check_replay_inputs.py <工程.al> --root <移交根> --stage syn`，布局输入使用 pnr。间接 include 和 IP 初始化数据仍需追踪。

- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
td -tcl
# 在已核对工作目录的 TD Tcl 会话中执行
source <导出的工程脚本.tcl>
```

## 验收与停止条件

交付可复跑入口、起始目录、输入清单与两次构建对照。文件字节相同可记录摘要；非确定性结果应按器件、约束覆盖、资源和时序逐项比较。

## 本技能示例

用 `$readable-verilog-td-revision-control 把当前 .al 工程移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [安路官方 FAQ：导出流程 Tcl](https://tech.anlogic.com/Cn/Index/index/p/2/cate/32/cates/44.html)
- [SWUG103 设计流程手册入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG103)
