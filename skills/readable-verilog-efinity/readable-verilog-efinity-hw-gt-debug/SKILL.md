---
name: readable-verilog-efinity-hw-gt-debug
description: Use Efinity Transceiver Debugger to inspect supported lanes, PRBS errors and eye observations. Compare runs only when rate, test mode, lane and observation window agree.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 高速收发器链路与误码诊断

分清链路未启动、接收未锁定、在稳态观测到误码及测试量不足。

## 选择入口与准备材料

限定到受支持的器件、板卡和已带调试功能的收发器设计。记录 PHY、lane、线速、参考时钟和测试连接。

开始前应能定位：收发器实例、lane、方向、参考频率/线速、码型、回环点、计数单位与复位方式、起止时刻、锁定及失锁记录。

## 工程操作

1. 在 Transceiver Debugger 中识别目标 PHY 并先读取链路状态。根据原生教程选择正常链路或配套 BIST/PRBS 工程；切换测试模式会中断业务。

2. 检查收发路径的锁定与码型，确定环回边界，开启测量并记录同一 lane 的计数和时间窗。眼扫单独保存扫描轴、设置与原始图，不能把眼图颜色直接当作业务误码率。

3. 若眼图打不开，先查下载映像和调试路径；若近端正常而外部失败，再查通道连接、时钟和 EQ。比较时保持扫描尺度与线速一致。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 两端都没有锁定 | 先核对参考钟、复位、线速、lane 和 pattern；分清 PLL 锁定与检查器码型锁定。 | 锁定前的时间不算有效误码统计窗口。 |
| 内部回环过、外部不过 | 保持同一 lane/设置，分别保存近端条件与外部链路条件，再检查线路、对端及均衡。 | 一次回环只覆盖该回环点包住的电路。 |
| 零错误但目标很严格 | 用实际检查位数给出置信上限；若计数饱和、回绕、清零或期间失锁，另起窗口。 | 短窗零错误只支持本次观测量，不证明无误码。 |

## 证据与验收

输出实际测量方法、测试窗、错误或失锁和恢复的配置；未取得计数时仅报告眼扫或锁定证据。

[check_prbs_window.py](scripts/check_prbs_window.py) 用于PRBS 观测窗、锁定状态与误码统计。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

## 本技能示例

调用 `$readable-verilog-efinity-hw-gt-debug 检查当前板卡的收发器通道的两次 PRBS 读数，核对速率、码型和锁定连续性，判断采样位数是否足以支撑目标误码率。`。从技能目录打开[比较一个 PRBS 计数窗](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 官方文档依据

[Efinity Transceiver Debugger Tutorial](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=EFN-XCVR-DEBUG)
