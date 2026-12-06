---
name: readable-verilog-td-hw-ddrmc-debug
description: Diagnose Anlogic DDR3 initialization and user-port traffic from the generated controller, board constraints and ChipWatcher traces. Report training only at the granularity exposed by the core.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 存储控制器训练与校准诊断

从当前控制器真实可读的状态定位初始化、校准或用户读写最先异常的位置。

## 选择入口与准备材料

限当前板卡的安路 DDR3 IP、生成工程和所采用的用户接口；取得板卡 DDR 型号、数据位宽、时钟复位关系及当前核随附的 UG915。

开始前应能定位：控制器实例、器件/板卡、内存类型与拓扑、构建、时钟与复位、训练轮次、原始状态、能取得的 rank/byte 结果。

## 工程操作

1. 从实际生成模块和参考设计取初始化完成、复位、PLL 锁定和用户读有效端口，写下各信号极性。用 ChipWatcher 在各信号所属时钟域观察，先确认时钟和复位链，再观察初始化完成的先后。

2. 若完成标志不来，逐项核对生成参数的颗粒组织、参考时钟、封装与板级约束。只有原核提供阶段或字节状态时才记录该细分结果，禁止从单一完成位推断每字节眼宽。

3. 初始化后仅在允许使用的测试地址窗口做不同地址和数据图样的写后读。保留命令被接受和读数据有效的采样，区分校准超时与控制器已就绪但业务握手失败。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 长时间未进入训练 | 先检查参考时钟、复位释放顺序及控制器配置；区分无观测通路和确实无启动。 | 无法确认前置条件时不评价裕量。 |
| 整体完成但某一 lane 无数据 | 按所选核的训练阶段和报告粒度重查有效 lane、mask、状态采样时刻。 | 单一 ready 位只验收控制器级条件。 |
| 训练通过、读写仍错 | 用获准的测试区域和已知图样记录接受的地址、命令及读有效；排查映射和业务路径。 | 记录首个失败地址/位，为不同阶段保留两份结论。 |

## 证据与验收

若只能取得整体完成标志，验收限制到控制器级。整片覆盖、跨温度或裕量测试需要另外的观测。

[check_training_report.py](scripts/check_training_report.py) 用于按控制器、rank 或 lane 核对训练证据。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

## 本技能示例

调用 `$readable-verilog-td-hw-ddrmc-debug 检查UG915 对应的 DDR3 核，定位初始化卡住的阶段，分别报告工具可见的训练结果和用户接口读写证据。`。从技能目录打开[定位训练失败的阶段和范围](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 官方文档依据

[安路 UG915 DDR3 IP 手册入口](https://www.anlogic.com/Cn/Index/search/wd/UG915) · [安路技术 FAQ：器件、编译与在线调试](https://tech.anlogic.com/Cn/Index/index/p/2/cate/32/cates/44.html)
