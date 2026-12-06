---
name: readable-verilog-td-hw-gt-debug
description: Diagnose supported Anlogic PH transceiver lanes using their available lock, loopback and PRBS observations. Check rate, counter continuity and the statistical limit of a zero-error run.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 高速收发器链路与误码诊断

分清链路未启动、接收未锁定、在稳态观测到误码及测试量不足。

## 选择入口与准备材料

先从目标 IP 配置确定收发器系列、lane、上下行线速、参考时钟和可用的 PRBS/环回接口；使用对应系列的 SERDES 用户手册与寄存器表。

开始前应能定位：收发器实例、lane、方向、参考频率/线速、码型、回环点、计数单位与复位方式、起止时刻、锁定及失锁记录。

## 工程操作

1. 核对目标 lane 的 PLL/接收锁定与复位完成，再确认 TX 码型与对端 checker 相同。若生成的工程封装未引出 PRBS 控制或错误计数，只能做现有状态观察或准备受控诊断构建。

2. 用同一时钟基准记录开始与结束的有效比特、错误和失锁记录。先验证本地可用的回环边界，再按需改变一项条件验证外部线缆/对端，分别保存两次结果。

3. 出现持续错误时优先查参考时钟、极性、线速和码型；只有外部回环异常才继续查连接和接收均衡。不得沿用另一代 PH 的物理寄存器地址。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 两端都没有锁定 | 先核对参考钟、复位、线速、lane 和 pattern；分清 PLL 锁定与检查器码型锁定。 | 锁定前的时间不算有效误码统计窗口。 |
| 内部回环过、外部不过 | 保持同一 lane/设置，分别保存近端条件与外部链路条件，再检查线路、对端及均衡。 | 一次回环只覆盖该回环点包住的电路。 |
| 零错误但目标很严格 | 用实际检查位数给出置信上限；若计数饱和、回绕、清零或期间失锁，另起窗口。 | 短窗零错误只支持本次观测量，不证明无误码。 |

## 证据与验收

本专题覆盖有 PRBS 检查路径的工程；没有厂商眼扫入口时只报告实际取得的锁定、误码与窗口，不绘制眼图。

[check_prbs_window.py](scripts/check_prbs_window.py) 用于PRBS 观测窗、锁定状态与误码统计。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

## 本技能示例

调用 `$readable-verilog-td-hw-gt-debug 检查当前 PH 系列通道的两次 PRBS 读数，核对速率、码型和锁定连续性，判断采样位数是否足以支撑目标误码率。`。从技能目录打开[比较一个 PRBS 计数窗](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 官方文档依据

[安路 UG709 SERDES 手册入口](https://www.anlogic.com/Cn/Index/search/wd/UG709) · [安路 IPUG014 SERDES 配置入口](https://www.anlogic.com/Cn/Index/search/wd/IPUG014)
