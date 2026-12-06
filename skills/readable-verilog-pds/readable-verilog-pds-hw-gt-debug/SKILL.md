---
name: readable-verilog-pds-hw-gt-debug
description: Inspect Pango HSST lane status and supported PRBS or scan operations in Fabric Debugger. Correlate lane selection, loopback, lock losses and counter deltas.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 高速收发器链路与误码诊断

分清链路未启动、接收未锁定、在稳态观测到误码及测试量不足。

## 选择入口与准备材料

先区别 Logos HSST、Logos2 HSSTLP 等系列，核对所在 quad/lane、参考时钟和当前生成 IP 是否导出了 debug bus。

开始前应能定位：收发器实例、lane、方向、参考频率/线速、码型、回环点、计数单位与复位方式、起止时刻、锁定及失锁记录。

## 工程操作

1. 从该型号 HSST 手册选择 TX/RX 支持的 PRBS 模式和环回边界。检查 PLL、接收恢复和通道启动状态，再在匹配两端的码型下观察 checker。

2. PDS Fabric Debugger 提供 HSST 调试操作的设备才使用其相应页面。用同一设置读取本次计数、锁定丢失和测量窗口。若使用扫描，保留原生扫描结果；工具显示眼图并不直接给出用户业务 BER。

3. 近端与外部环回分别记录。出现误码时先区分码型、通道、数据宽度或时钟失配，再只改变一个均衡/通道参数。恢复原业务模式后重新确认锁定。

## 原生入口操作示例

在 Fabric Debugger 选定 HSST、通道和测试模式，先读状态。在允许中断该测试通道的时间窗内按当前界面的 scan 索引开始扫描，结束后停止并保留锁定、扫描坐标与错误计数。 [hsst_scan.tcl](scripts/hsst_scan.tcl)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 两端都没有锁定 | 先核对参考钟、复位、线速、lane 和 pattern；分清 PLL 锁定与检查器码型锁定。 | 锁定前的时间不算有效误码统计窗口。 |
| 内部回环过、外部不过 | 保持同一 lane/设置，分别保存近端条件与外部链路条件，再检查线路、对端及均衡。 | 一次回环只覆盖该回环点包住的电路。 |
| 零错误但目标很严格 | 用实际检查位数给出置信上限；若计数饱和、回绕、清零或期间失锁，另起窗口。 | 短窗零错误只支持本次观测量，不证明无误码。 |

## 证据与验收

依据为目标系列 HSST 手册的 PRBS Checker 章节，以及随 PDS 提供的 Fabric Debugger HSST 命令章节。

[check_prbs_window.py](scripts/check_prbs_window.py) 用于PRBS 观测窗、锁定状态与误码统计。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

## 本技能示例

调用 `$readable-verilog-pds-hw-gt-debug 检查当前 HSST通道的两次 PRBS 读数，核对速率、码型和锁定连续性，判断采样位数是否足以支撑目标误码率。`。从技能目录打开[比较一个 PRBS 计数窗](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 官方文档依据

[Logos HSST 使用指南：收发器与 PRBS Checker](https://www.pangomicro.com/en/uploads/32574081_1711096045.pdf) · [PDS 官方软件与随附用户手册](https://www.pangomicro.com/resources/software/pds/)
