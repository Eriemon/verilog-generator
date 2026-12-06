---
name: readable-verilog-gowin-hw-ddrmc-debug
description: Trace Gowin DDR3 calibration and user transactions using the generated IP status ports and clocked observations. Localize missing initialization or failed readback.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 存储控制器训练与校准诊断

从当前控制器真实可读的状态定位初始化、校准或用户读写最先异常的位置。

## 选择入口与准备材料

以 DDR3 Memory Interface 的目标器件、颗粒参数、时钟和引脚约束为输入。准备可观察 rst_n、pll_lock、ddr_rst 及 init_calib_complete 的构建。

开始前应能定位：控制器实例、器件/板卡、内存类型与拓扑、构建、时钟与复位、训练轮次、原始状态、能取得的 rank/byte 结果。

## 工程操作

1. 按核手册核对输入复位的同步释放，确认 pll_lock 由相应 PLL 的 LOCK 驱动。检查输出 ddr_rst 与训练完成指示，保存启动时间线而非只截最后一个高电平。

2. 若校准失败，先核对 memory_clk、复位、bank 供电和颗粒拓扑，再检查控制器与 PHY 的配对。若校准后读写失败，另观察用户侧命令、地址和返回有效条件。

3. 在可使用的测试区比较不同图样和地址，仅在该核提供相应 PHY 诊断时再分析具体 lane；核心初始化标志不能换算成采样眼宽。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 长时间未进入训练 | 先检查参考时钟、复位释放顺序及控制器配置；区分无观测通路和确实无启动。 | 无法确认前置条件时不评价裕量。 |
| 整体完成但某一 lane 无数据 | 按所选核的训练阶段和报告粒度重查有效 lane、mask、状态采样时刻。 | 单一 ready 位只验收控制器级条件。 |
| 训练通过、读写仍错 | 用获准的测试区域和已知图样记录接受的地址、命令及读有效；排查映射和业务路径。 | 记录首个失败地址/位，为不同阶段保留两份结论。 |

## 证据与验收

分别报告初始化、训练、用户读写及复测条件。

[check_training_report.py](scripts/check_training_report.py) 用于按控制器、rank 或 lane 核对训练证据。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

## 本技能示例

调用 `$readable-verilog-gowin-hw-ddrmc-debug 检查当前 Gowin DDR3 核，定位初始化卡住的阶段，分别报告工具可见的训练结果和用户接口读写证据。`。从技能目录打开[定位训练失败的阶段和范围](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 官方文档依据

[IPUG281 DDR3 初始化与用户接口](https://www.gowinsemi.com/upload/database_doc/2009/document/6820d9f57274d.pdf)
