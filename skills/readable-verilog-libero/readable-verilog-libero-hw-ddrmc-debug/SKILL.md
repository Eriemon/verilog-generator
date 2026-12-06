---
name: readable-verilog-libero-hw-ddrmc-debug
description: Diagnose supported PolarFire SoC MSS or fabric DDR training using the correct core-specific status. Identify stage coverage and cross-check post-training memory traffic.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 存储控制器训练与校准诊断

从当前控制器真实可读的状态定位初始化、校准或用户读写最先异常的位置。

## 选择入口与准备材料

先选 MSS DDR 或 fabric DDR：MSS 训练用对应固件的初始化调试日志和 Memory Log Analyzer；由 Libero 生成的 fabric DDR 使用 SmartDebug 支持的训练分析入口。

开始前应能定位：控制器实例、器件/板卡、内存类型与拓扑、构建、时钟与复位、训练轮次、原始状态、能取得的 rank/byte 结果。

## 工程操作

1. 记录器件、DDR 类型、rank、数据位宽、参考时钟、复位与训练尝试。MSS 需要预先启用 DDR 初始化日志，在冷启动期间捕获；不得用另一次启动的片段补齐当前记录。

2. 在匹配控制器的分析工具中找最后通过和首个失败的步骤，核对有效 lane、校准状态及原始单位。没有启用日志时只可报告观察不足。

3. 训练完成后在约定的测试区检查读写，区分训练、地址解码和软件缓存问题。重训或重新初始化会改变运行状态，应先保留基准。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 长时间未进入训练 | 先检查参考时钟、复位释放顺序及控制器配置；区分无观测通路和确实无启动。 | 无法确认前置条件时不评价裕量。 |
| 整体完成但某一 lane 无数据 | 按所选核的训练阶段和报告粒度重查有效 lane、mask、状态采样时刻。 | 单一 ready 位只验收控制器级条件。 |
| 训练通过、读写仍错 | 用获准的测试区域和已知图样记录接受的地址、命令及读有效；排查映射和业务路径。 | 记录首个失败地址/位，为不同阶段保留两份结论。 |

## 证据与验收

分别列出 MSS/fabric 路径、工作条件、覆盖范围和内存数据验证，不用一个全局锁定位替代完整报告。

[check_training_report.py](scripts/check_training_report.py) 用于按控制器、rank 或 lane 核对训练证据。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

## 本技能示例

调用 `$readable-verilog-libero-hw-ddrmc-debug 检查当前 PolarFire SoC DDR 训练日志，定位初始化卡住的阶段，分别报告工具可见的训练结果和用户接口读写证据。`。从技能目录打开[定位训练失败的阶段和范围](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 官方文档依据

[MSS DDR Memory Log Analyzer 与 fabric DDR 入口](https://onlinedocs.microchip.com/oxy/GUID-7F276F66-9418-456E-9FA3-8E7EE40C9E25-en-US-7/GUID-174402C0-E316-4BF8-BA7F-28E312E9049D.html)
