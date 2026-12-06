---
name: readable-verilog-efinity-simulate-rtl
description: Run Efinity RTL simulation with the intended testbench and identify compile, elaboration or functional failures from the transcript.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · RTL 仿真与结果判定

运行 Efinity 工程的指定仿真阶段并从本轮 transcript 作出可复验判定。

## 输入与适用范围

取得工程 XML、设计顶层与 testbench 顶层、有效宏、模型/器件库、仿真数据文件和成功或失败标志。

## 工程操作

1. 在工程工作目录使用 efx_run.py 的 rtlsim，显式指定 --tb 与 --tb_top（适用时）；Windows 用 efx_run.bat。若任务为 mapsim 或 pnrsim，先取得对应实现阶段的网表和所需模型。
2. 核对模拟器实际加载的顶层、库和文件；将编译、展开、运行分开。缺原语先检查库，仿真时数值不符再定位第一个期望/实测分叉。
3. 重放用户要求的激励、时钟、宏及观察条件；仅对有判据的事务记录通过。

## 按 Efinity 仿真阶段选择验证入口

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 阶段 | 纯 RTL 用 rtlsim；mapsim、pnrsim 需要先取得相应网表并核对仿真模型。记录项目使用的统一或分离流程。 | 阶段不符时先改调用和输入，不通过修改功能期望规避错误。 |
| 顶层 | 显式设置 --tb 和 --tb_top，核对宏、库、初始化文件和实际加载的实例；板级工程可能同时有模块级和系统级测试台。 | 下属模块通过时不能将其终止行当作系统测试完成。 |
| 失配 | 对比复位、第一笔事务以及分歧拍的有效/数据；延迟验证另取 SDF 实例和标注日志。 | 超时、缺模型与值错误分别报告；若用例没有自检，保存可观察波形边界。 |

### 选择能判定功能的观测点

从生成的仿真脚本取得模块库、宏及初始化文件。使用项目 XML 对照本轮启用的设计输入，明确测试台是直接驱动 RTL 边界，还是依赖未建模的外设接口，再判定超时的原因。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
efx_run.py <工程.xml> --flow rtlsim --tb <测试台文件> --tb_top <测试顶层>
```

## 验收与停止条件

交付本次命令、阶段、终止行或第一条失配；请求时序仿真时另查成功回标的实例与范围。

## 本技能示例

用 `$readable-verilog-efinity-simulate-rtl 复现当前 Efinity 项目 XML中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [Efinity Command-Line Interface User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI)
