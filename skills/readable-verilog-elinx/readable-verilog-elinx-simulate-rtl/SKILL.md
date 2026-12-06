---
name: readable-verilog-elinx-simulate-rtl
description: Run or diagnose eHiway eLinx RTL and netlist simulations in ModelSim, checking device libraries, sampling time and testbench completion.
metadata:
  version: "v1.0.0"
---

# 中科亿海微 eLinx · RTL 仿真与结果判定

运行 eLinx 工程的功能仿真或诊断已有 ModelSim 日志，确认测试对设计做了哪些检查。

## 输入与适用范围

取得 DUT 与测试顶层、源清单、器件/IP 模型、宏、库映射和结束判据。明确用户要求 RTL、生成 IP 还是综合网表。

## 工程操作

1. RTL 模式编译实际设计与所需行为模型；网表模式另取同轮网表、原语库和初始化数据。分别保留库、设计/网表、测试台的编译日志。
2. 按工程约定的工作目录运行对应 .do 或 simulator 命令。绑定失败回到库与模块；仿真启动后才分析复位、时间单位、激励和输出有效拍。
3. 以本轮退出码和本测试独有终止行共同判定，保留最早失配。日志截断、超时或同一用例重复结束时先确认运行边界。

## 日志、模型与用例标签的三层核查

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 编译/绑定 | 分别保存器件库、设计 RTL 或 VQM、测试台日志。记录实际绑定模块与仿真启动目录，不把综合顶层当成测试根。 | 前一阶段已失败时，后续没有波形是结果而非另一个根因。 |
| 数据初始化 | 核对各存储原语引用的 MIF、复位时标与 IP 的准备条件。 | 初始值差异先在可追溯的模型副本做对照，保留原生网表。 |
| 终止 | 用模拟器退出码与该测试标签的整行语义判定。其他测试的 PASS、同次运行的 Fatal、重复结束行要单列。 | 缺标记或运行范围不明时返回未完成，不能将正常退出视为通过。 |

### 选择能判定功能的观测点

先确认本次测试台选择行为模型还是已有网表。若纯 RTL 自检正常而网表阶段首个实例无法绑定，核对该网表所需器件模型；若仿真已进入驱动过程，则在首个有效读写事务处比较输出。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $compileLog,$elabLog,$runLog -Pattern 'Error|Fatal|PASS|FAIL' | Select-Object Path,LineNumber,Line
```

## 执行入口

- [check_simulation_marker.py](scripts/check_simulation_marker.py)：从单轮 transcript 提取用例标签、终止行和原生错误；传入真实模拟器返回码。
- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_simulation_marker.py <运行日志> --tag <用例标签> --returncode <退出码>
```

## 验收与停止条件

输出实际已执行阶段和模型来源；RTL 通过、网表功能通过及布线后时序是分别验证的结论。

## 本技能示例

用 `$readable-verilog-elinx-simulate-rtl 复现当前 eLinx 工程中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [亿灵思官方产品说明](https://www.ehiway.cn/pro/PMcAtVVDUh.html)
