---
name: readable-verilog-gowin-simulate-rtl
description: Run functional simulation of Gowin RTL or generated IP and distinguish library setup failures from functional mismatches.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · RTL 仿真与结果判定

运行或复诊 Gowin 工程的 RTL 与生成 IP 功能仿真。

## 输入与适用范围

先从工程/生成脚本确定设计源、仿真源、逻辑库、所选阶段及测试顶层。记录初始化文件的运行时解析目录。

## 工程操作

1. 纯 RTL 可直接编译设计与自检台；生成 IP 使用其模型清单、对应器件系列的原语库和仿真脚本。对同名实现只选当前阶段所需的一份。
2. 从日志的编译、绑定、运行顺序找首个失败点。若模块已加载而数据为未知，按复位、使能、采样时间和数据文件顺序取证。
3. 对照同一输入的预期事务与观测，必要时保留波形及首个分歧附近的信号；避免混用其他测试根的 PASS。

## 从原生仿真工程中辨认 DUT

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 输入 | 以当前 GPRJ 或 IP 随附 .do 为入口，确认工作库、器件系列和测试顶层；记录仿真目录相对引用。 | 缺 prim_sim 或生成 .vo 时，先确认本核清单，不能用另一个器件模型填空。 |
| 运行 | 先核对 vsim 等实际加载的层次，再观察复位、使能和第一笔有效事务；ROM/RAM 初始化需要检查仿真运行目录。 | 一直等待时标出未满足的条件与时间，避免用加长运行时间代替诊断。 |
| 复验 | 比较行为模型与原生生成模型时保持相同激励、宏和采样沿；读回完整的用例终止行和返回码。 | 若只打开波形或执行了固定时间，报告观察范围，不能替用户推断 PASS。 |

### 选择能判定功能的观测点

从生成的脚本确认器件 prim_sim 模型和 DUT 进入的逻辑库，检查运行时使用的测试顶层。若 ROM 输出不符，先追初始化文件、地址、读使能和输出有效周期，再读取该用例的退出标记。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/run_simulation.py --top <测试顶层> --pass-line "<完整终止行>" <设计源> <测试台>
```

## 验收与停止条件

交付源/库/顶层、实际运行状态与测试自己的结束条件。完整工具流程需要本次模型和 transcript。

## 本技能示例

用 `$readable-verilog-gowin-simulate-rtl 复现当前 .gprj 工程中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [SUG100 云源软件用户指南](https://cdn.gowinsemi.com.cn/SUG100.pdf)
