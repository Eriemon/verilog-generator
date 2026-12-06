---
name: readable-verilog-pds-hw-ddrmc-debug
description: Diagnose Pango memory-controller training with the generated core's debug ports. For Logos2 HMIC_S, decode raw calibration state, error and gate-window fields from a captured sample.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 存储控制器训练与校准诊断

从当前控制器真实可读的状态定位初始化、校准或用户读写最先异常的位置。

## 选择入口与准备材料

取得 HMIC_S 配置、器件、DDR 类型和位宽、板级引脚、时钟与当前构建标识。先确认工程暴露了哪些 debug 接口。

开始前应能定位：控制器实例、器件/板卡、内存类型与拓扑、构建、时钟与复位、训练轮次、原始状态、能取得的 rank/byte 结果。

## 工程操作

1. 记录复位、CPD/PLL 状态、初始化指示和训练的第一处错误。不要仅凭示例顶层中名为 ddr_init_done 的信号推断全训练通过；按本配置对照信号定义与 normal 状态。

2. 按 UG042003 的 debug_calib_ctrl 查 calib_error 与训练状态，再按 debug_data 解释 gate 校准窗口等字段。gate_check_pass 存在完成后清零的语义，单次低电平不能单独证明失败。

3. 按参考工程使用只读调试端口或已接好的串口读回，保留原始字和采样时刻。若错误集中在特定 byte/stage，检查对应 DQS/DQ 组、约束与训练条件；重新训练前先保存故障记录。

## 原生入口操作示例

Logos2 HMIC_S 可以直接解码同一触发窗口的两个原始调试端口。读取 coarse slip、读时钟、gate 窗口、主状态和错误位。保留原字与采样时刻；单次错误位为零仍需检查训练完成及实际读写。 [decode_hmic_training.py](scripts/decode_hmic_training.py)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 长时间未进入训练 | 先检查参考时钟、复位释放顺序及控制器配置；区分无观测通路和确实无启动。 | 无法确认前置条件时不评价裕量。 |
| 整体完成但某一 lane 无数据 | 按所选核的训练阶段和报告粒度重查有效 lane、mask、状态采样时刻。 | 单一 ready 位只验收控制器级条件。 |
| 训练通过、读写仍错 | 用获准的测试区域和已知图样记录接受的地址、命令及读有效；排查映射和业务路径。 | 记录首个失败地址/位，为不同阶段保留两份结论。 |

## 证据与验收

normal 后再执行测试区读写。状态机复位/训练完成和实际数据正确必须分别验收。

[check_training_report.py](scripts/check_training_report.py) 用于按控制器、rank 或 lane 核对训练证据。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

## 本技能示例

调用 `$readable-verilog-pds-hw-ddrmc-debug 检查HMIC_S 的 debug_data 和 debug_calib_ctrl，定位初始化卡住的阶段，分别报告工具可见的训练结果和用户接口读写证据。`。从技能目录打开[定位训练失败的阶段和范围](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 官方文档依据

[Logos2 HMIC_S IP 用户指南：示例设计及调试接口](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)
