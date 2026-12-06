---
name: readable-verilog-lattice-hw-ddrmc-debug
description: Analyze training and calibration observations for supported Lattice memory interfaces, including LPDDR4. Localize a failed stage or lane and separate readiness from successful memory traffic.
metadata:
  version: "v1.0.0"
---

# Lattice · 存储控制器训练与校准诊断

从当前控制器真实可读的状态定位初始化、校准或用户读写最先异常的位置。

## 选择入口与准备材料

- **Radiant**。所引 DDR Memory Controller IP 手册给出了建立目标工程、生成 IP 和开启硬件观测的流程。核对本工程的 IP、调试接口和板卡，按实际启用的报告解释结果。
- **Diamond**。对已有存储器工程，先取该器件及 IP 自身的训练状态定义、参考板设计及采集时钟。只有整体完成位时，判定到控制器就绪为止。
- **iCEcube2**。先核对具体设计中是否有执行训练并提供状态的存储器控制器。仅有外部存储器引脚或基础读写测试时，可以报告事务结果，暂无该控制器训练诊断依据。

在明确支持 Memory Controller Debug Interface 的 LPDDR4 IP 配置中使用 Reveal Analyzer。先核对实际器件、控制器类型、rank、数据宽度和生成设置。

开始前应能定位：控制器实例、器件/板卡、内存类型与拓扑、构建、时钟与复位、训练轮次、原始状态、能取得的 rank/byte 结果。

## 工程操作

1. 从校准状态开始，记录当前训练尝试与配置；按 Calibration Status、ODT、VREF 和 Calibration Margin Report 各自含义读取结果。不要把其他 DDR 类型的界面当作同一诊断核。

2. 保留所有要求的 lane/rank 的裕量及单位，找出最弱项和首个失败阶段；控制器总通过但缺某个 lane 的报告时只能验收已覆盖部分。

3. 在授权的测试窗口保存基准后，才改变单项 ODT/VREF 或重启训练；保持同一环境比较。训练后另以已知地址和图样核查数据。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 长时间未进入训练 | 先检查参考时钟、复位释放顺序及控制器配置；区分无观测通路和确实无启动。 | 无法确认前置条件时不评价裕量。 |
| 整体完成但某一 lane 无数据 | 按所选核的训练阶段和报告粒度重查有效 lane、mask、状态采样时刻。 | 单一 ready 位只验收控制器级条件。 |
| 训练通过、读写仍错 | 用获准的测试区域和已知图样记录接受的地址、命令及读有效；排查映射和业务路径。 | 记录首个失败地址/位，为不同阶段保留两份结论。 |

## 证据与验收

记录原始报告和设置恢复结果；裕量变化、训练通过和业务读写正确应各自报告。

[check_training_report.py](scripts/check_training_report.py) 用于按控制器、rank 或 lane 核对训练证据。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

## 本技能示例

调用 `$readable-verilog-lattice-hw-ddrmc-debug 检查当前 LPDDR4 训练记录，定位初始化卡住的阶段，分别报告工具可见的训练结果和用户接口读写证据。`。从技能目录打开[定位训练失败的阶段和范围](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 官方文档依据

[DDR Memory Controller：LPDDR4 Reveal 调试界面](https://www.latticesemi.com/api/document/download?id=53685)
