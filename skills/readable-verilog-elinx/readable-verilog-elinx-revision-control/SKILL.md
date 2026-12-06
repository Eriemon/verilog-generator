---
name: readable-verilog-elinx-revision-control
description: Reconstruct an eHiway eLinx project stage from its Tcl, source files, constraints and generated inputs, and verify the resulting artifacts.
metadata:
  version: "v1.0.0"
---

# 中科亿海微 eLinx · 工程移交与干净重建

重建 eLinx 工程的指定阶段，并核对综合到实现的交接文件。

## 输入与适用范围

记录器件、顶层、目标阶段、各阶段实际启动目录和原项目命令。输入区分源码、IP 再生配置、物理约束和时序约束。

## 工程操作

1. 从 Tcl 及工程清单追踪宏、包含目录、初始化文件和外部网表。对无源码的必要模型保留来源、校验值和逻辑库名；不把旧工作目录整体当作输入。
2. 在空副本运行原生综合入口，核对实际生成的网表与成功日志。若继续实现，按后端约定传入本轮网表、管脚约束与 SDC，分别记录输出。
3. 比较两份独立执行的输入、阶段状态和新产物。门级仿真与码流若在交付范围内，分别核对模型清单、测试台、实现报告和输出路径。

## 恢复可独立执行的阶段边界

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 基准 | 分别登记设计根、器件、综合 Tcl、后端入口及各自 cwd，注明交付要求止于哪一步。 | 同名正常设计与旁路变体不得共享上一轮的结果目录。 |
| 移交 | 收齐有效 HDL、IP、宏、初始化文件和约束；实际使用 VQM/PSF 交接时记录产生和消费它们的两个步骤。 | 清单遗漏 MIF 可能只在运行时表现为读数错误，应在移交前核对。 |
| 验收 | 先验证综合退出与新网表，再按需求取布局、布线或码流与日志；两次独立运行以同一阶段为界比较。 | 源文件哈希相同而策略或目标不同，不能判定复现成功。 |

### 证明可重建，而不只是可复制

复现时分别记录前端生成 VQM 的运行目录和后端读取 VQM 的实际位置。旁路变体与完整实现可能使用同一文件名，验收应同时比较顶层接口、输入摘要和后端所选约束。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath $synthScript,$netlist,$initializationFile
```

## 执行入口

- [run_synthesis.py](scripts/run_synthesis.py)：在工程要求的工作目录调用原生综合 Tcl，记录进程状态并要求生成该次的新网表。
- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
python <本技能>/scripts/run_synthesis.py <综合.tcl> <预期网表> --log <新日志>
```

## 验收与停止条件

缺综合 Tcl 或模型时报出缺失位置；之前目录中的网表与码流不补作当前阶段证据。

## 本技能示例

用 `$readable-verilog-elinx-revision-control 把当前 eLinx 工程移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [亿灵思官方产品说明](https://www.ehiway.cn/pro/PMcAtVVDUh.html)
