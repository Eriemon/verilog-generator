---
name: readable-verilog-gowin-hw-gt-debug
description: Diagnose Gowin GW5AT SerDes using the configured PHY, lane status and supported PRBS measurements. Bound BER conclusions by the observed bit count.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 高速收发器链路与误码诊断

分清链路未启动、接收未锁定、在稳态观测到误码及测试量不足。

## 选择入口与准备材料

适用于工程内已实现测试路径的 GW5AT 通道或厂商提供的通道评估设计，先确认实际开放的 checker、状态端口以及允许的速率。

开始前应能定位：收发器实例、lane、方向、参考频率/线速、码型、回环点、计数单位与复位方式、起止时刻、锁定及失锁记录。

## 工程操作

1. 核对参考时钟、lane 分配、极性、TX/RX 模式和环回位置。选择双方支持的码型；没有计数读口时，应先说明只能取得锁定或厂商评估结果。

2. 在同一设置下记录有效计数窗和失锁事件；分别测试内部与外部路径，逐一更换线缆或 EQ 设置。比较眼图要使用相同 lane、速率、扫描方法和尺度。

3. 将误码与 checker 未同步、窗口内失锁、计数饱和区分。厂商 GW5AT 通道评估报告中的内部眼图是其测试方法的结果，不是通用 GUI 命令。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 两端都没有锁定 | 先核对参考钟、复位、线速、lane 和 pattern；分清 PLL 锁定与检查器码型锁定。 | 锁定前的时间不算有效误码统计窗口。 |
| 内部回环过、外部不过 | 保持同一 lane/设置，分别保存近端条件与外部链路条件，再检查线路、对端及均衡。 | 一次回环只覆盖该回环点包住的电路。 |
| 零错误但目标很严格 | 用实际检查位数给出置信上限；若计数饱和、回绕、清零或期间失锁，另起窗口。 | 短窗零错误只支持本次观测量，不证明无误码。 |

## 证据与验收

保留板卡、传输介质和测量配置；只凭截图不能推导未测量的 BER。

[check_prbs_window.py](scripts/check_prbs_window.py) 用于PRBS 观测窗、锁定状态与误码统计。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

## 本技能示例

调用 `$readable-verilog-gowin-hw-gt-debug 检查当前 GW5AT通道的两次 PRBS 读数，核对速率、码型和锁定连续性，判断采样位数是否足以支撑目标误码率。`。从技能目录打开[比较一个 PRBS 计数窗](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 官方文档依据

[GW5AT SerDes 通道评估](https://www.gowinsemi.com/upload/database_doc/3235/document/688c0e65443ac.pdf) · [Gowin Customized PHY IP](https://www.gowinsemi.com/upload/database_doc/2567/document/683a135ba221f.pdf)
