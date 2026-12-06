---
name: readable-verilog-lattice-hw-gt-debug
description: Diagnose supported Lattice SerDes links using available PRBS, loopback and eye-scan observations. Check lane selection, test topology and error-counting conditions.
metadata:
  version: "v1.0.0"
---

# Lattice · 高速收发器链路与误码诊断

分清链路未启动、接收未锁定、在稳态观测到误码及测试量不足。

## 选择入口与准备材料

Diamond 的 ECP5/ECP5-5G Versa 板走与其 PCS 设置及板级连接匹配的演示路径。核查示例选用的参考时钟及收发方向，再进入环回或误码测试；移植到另一种板卡时要重新确认这些条件。

以 ECP5/ECP5-5G Versa SerDes Eye Demo 或支持的 Reveal SerDes 调试功能为入口。先确认 lane、PCS 模式、线速、参考时钟及正在运行的评估映像。

开始前应能定位：收发器实例、lane、方向、参考频率/线速、码型、回环点、计数单位与复位方式、起止时刻、锁定及失锁记录。

## 工程操作

1. 确认 RX 锁定和 TX 码型匹配；按实际硬件连线选择内部或外部回环。在调试工具中由实际 lane 选择眼扫、PRBS 或错误计数入口。

2. 从稳定状态开始，记录观测窗、检查比特和错误；每次只调一项 TX/RX 设置并重新等待锁定。眼扫比较保持横纵范围、采样量和通道一致。

3. 内部回环正常、经板外路径失败时，分别检查连接、对端与通道损耗；眼图有开口但 BER 仍异常时查码型、间歇失锁及窗口长度。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 两端都没有锁定 | 先核对参考钟、复位、线速、lane 和 pattern；分清 PLL 锁定与检查器码型锁定。 | 锁定前的时间不算有效误码统计窗口。 |
| 内部回环过、外部不过 | 保持同一 lane/设置，分别保存近端条件与外部链路条件，再检查线路、对端及均衡。 | 一次回环只覆盖该回环点包住的电路。 |
| 零错误但目标很严格 | 用实际检查位数给出置信上限；若计数饱和、回绕、清零或期间失锁，另起窗口。 | 短窗零错误只支持本次观测量，不证明无误码。 |

## 证据与验收

结果限于受测映像、器件和 lane；不把 ECP5 演示选项通用于所有 Radiant 或 iCEcube2 设计。

[check_prbs_window.py](scripts/check_prbs_window.py) 用于PRBS 观测窗、锁定状态与误码统计。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

## 本技能示例

调用 `$readable-verilog-lattice-hw-gt-debug 检查当前 SerDes通道的两次 PRBS 读数，核对速率、码型和锁定连续性，判断采样位数是否足以支撑目标误码率。`。从技能目录打开[比较一个 PRBS 计数窗](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 官方文档依据

[ECP5/ECP5-5G SerDes Eye Demo](https://www.latticesemi.com/api/document/download?id=50998) · [Reveal 使用指南：Controller 与调试](https://www.latticesemi.com/api/document/download?id=53770)
