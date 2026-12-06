---
name: readable-verilog-efinity-hw-ddrmc-debug
description: Diagnose supported Efinix DDR interfaces using the matching Trion calibration debug core or Titanium LPDDR4 debug flow. Report the first failed stage and available lane evidence.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 存储控制器训练与校准诊断

从当前控制器真实可读的状态定位初始化、校准或用户读写最先异常的位置。

## 选择入口与准备材料

先分清 Trion DDR Calibration and Debug IP 与 Titanium LPDDR4 Debug Tool 示例；记录控制器、板卡、内存类型及当前生成配置。两套接口不可互换。

开始前应能定位：控制器实例、器件/板卡、内存类型与拓扑、构建、时钟与复位、训练轮次、原始状态、能取得的 rank/byte 结果。

## 工程操作

1. Titanium 按 AN056 的适用工程连接调试工具，读取初始化和训练信息；Trion 从校准/调试核及其配套工程读状态。记录参考时钟、复位释放、内存参数和本次训练起点。

2. 从最后成功阶段追第一处失败。只有实际导出 lane/rank 或裕量信息时才比较最弱项，保留原始字段和单位。不可将工具内部 tap 直接解释为时间。

3. 训练完成后按参考设计的已知内存区域做受控读写。若校准通过但数据失败，再查用户地址组织、握手和初始化数据；若准备重训，应先保存基准，因为状态会被覆盖。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 长时间未进入训练 | 先检查参考时钟、复位释放顺序及控制器配置；区分无观测通路和确实无启动。 | 无法确认前置条件时不评价裕量。 |
| 整体完成但某一 lane 无数据 | 按所选核的训练阶段和报告粒度重查有效 lane、mask、状态采样时刻。 | 单一 ready 位只验收控制器级条件。 |
| 训练通过、读写仍错 | 用获准的测试区域和已知图样记录接受的地址、命令及读有效；排查映射和业务路径。 | 记录首个失败地址/位，为不同阶段保留两份结论。 |

## 证据与验收

分别给出控制器就绪、训练覆盖和数据读写结果。

[check_training_report.py](scripts/check_training_report.py) 用于按控制器、rank 或 lane 核对训练证据。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

## 本技能示例

调用 `$readable-verilog-efinity-hw-ddrmc-debug 检查当前板上 DDR 核的校准导出，定位初始化卡住的阶段，分别报告工具可见的训练结果和用户接口读写证据。`。从技能目录打开[定位训练失败的阶段和范围](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 官方文档依据

[AN056 Titanium LPDDR4 Debug Tool](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=AN056) · [Trion DDR Calibration and Debug IP 指南](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=TRIONDDR-CALDBG-CORE)
