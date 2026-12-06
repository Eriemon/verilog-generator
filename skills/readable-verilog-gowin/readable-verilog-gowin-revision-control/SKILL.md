---
name: readable-verilog-gowin-revision-control
description: Rebuild a Gowin EDA project from its active source list, device options, constraints and IP files, then compare the requested outputs.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 工程移交与干净重建

以活动 GPRJ 或等价 Tcl 重建云源工程，核实用户指定阶段的真实输出。

## 输入与适用范围

确定目标器件、综合器、实现选项、顶层和输出基名。输入可来自受控工程或独立建项 Tcl，先确认哪一个是权威来源。

## 工程操作

1. 按 FileList 的路径、文件类型和启用标志恢复 HDL、CST、SDC 与 IP；继续追踪包含目录、初始化数据和已生成且不可再生的网表。不要只用文件扩展名决定是否忽略。
2. 先恢复需要再生的 IP，再打开已有工程或重放完整的 set_device/add_file/set_option 流程。在干净副本用 gw_sh 执行所需的 syn、pnr 或 all，保留实际工作目录。
3. 核对本轮综合、P&R 报告及输出基名。若有多个同名 .fs，将记录与当前工程和实现目录绑定后再比对。

## 把 GPRJ、构建脚本与实际交付的 FS 对起来

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 活动输入 | 从 GPRJ 读取启用状态、文件类型和器件；若权威入口是 Tcl，则用 set_device、add_file 和 set_option 还原相同设置。 | 存在但未启用的旧包装不应被通配符重新纳入。 |
| 再生顺序 | 先恢复 IPC、初始化数据、包含文件和生成源，保留需要的物理/时序约束及其顺序；核对复用脚、顶层与输出基名。 | 若源码依赖工具安装中的模型，记录取得方式及实际消费阶段。 |
| 重建比较 | 按要求止于 syn、pnr 或 all，在新副本核对报告所指的输出目录，再比较来源、资源、时序及码流。 | 同名 .fs 可能属于另一顶层；只接受当前日志和本次生成结果能对应的文件。 |

### 证明可重建，而不只是可复制

记录实际请求的 syn、pnr 或 all，并保存决定器件与输出名的工程选项。在干净目录重放时只比较同一阶段的产物；有旧 FS 而新运行停在综合时，用日志和新输出清单定位差异。

## 执行入口

- [synthesize_project.tcl](scripts/synthesize_project.tcl)：默认综合，通过 GOWIN_REBUILD_STAGE 可选 syn、pnr、all；GOWIN_PROJECT 指向工作副本。
- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
gw_sh <本技能>/scripts/synthesize_project.tcl
```

## 验收与停止条件

列出受控源与生成顺序、具体阶段、原生返回值和本轮文件。是否写入器件是独立的操作。

## 本技能示例

用 `$readable-verilog-gowin-revision-control 把当前 .gprj 工程移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [SUG1220 Tcl 命令用户指南](https://cdn.gowinsemi.com.cn/SUG1220.pdf)
