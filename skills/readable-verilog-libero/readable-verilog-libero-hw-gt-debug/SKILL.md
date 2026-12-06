---
name: readable-verilog-libero-hw-gt-debug
description: Use Microchip SmartDebug SmartBERT or Eye Monitor on a supported PolarFire transceiver. Verify lane identity, loopback placement, lock continuity and measured BER or scan evidence.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 高速收发器链路与误码诊断

分清链路未启动、接收未锁定、在稳态观测到误码及测试量不足。

## 选择入口与准备材料

确认器件支持 SmartDebug 对应的收发器测试，记录 lane、参考时钟、协议配置、线速、环回及对端条件。

开始前应能定位：收发器实例、lane、方向、参考频率/线速、码型、回环点、计数单位与复位方式、起止时刻、锁定及失锁记录。

## 工程操作

1. 进入 Debug Transceiver/SmartBERT，先查 lane 就绪。按对端设置选择 PRBS，再确定 on-die、off-die 或近端回环的测试边界；进入测试会中断原有业务链路。

2. 清楚标记起始窗口，取得锁定、有效比特和错误计数，防止重启计数或换 lane 后跨窗相减。有 Eye Monitor 时只对选中接收通道按相同尺度比较两次扫描。

3. 仅内部环回通过时继续检查板外路径和对端；窗口内失锁时停止 BER 判定。记录改变前后的 EQ 及恢复状态。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 两端都没有锁定 | 先核对参考钟、复位、线速、lane 和 pattern；分清 PLL 锁定与检查器码型锁定。 | 锁定前的时间不算有效误码统计窗口。 |
| 内部回环过、外部不过 | 保持同一 lane/设置，分别保存近端条件与外部链路条件，再检查线路、对端及均衡。 | 一次回环只覆盖该回环点包住的电路。 |
| 零错误但目标很严格 | 用实际检查位数给出置信上限；若计数饱和、回绕、清零或期间失锁，另起窗口。 | 短窗零错误只支持本次观测量，不证明无误码。 |

## 证据与验收

交付误码数、检查比特数、置信上限适用条件或眼图原件，不能把零次检出写成 BER 恒为零。

[check_prbs_window.py](scripts/check_prbs_window.py) 用于PRBS 观测窗、锁定状态与误码统计。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

## 本技能示例

调用 `$readable-verilog-libero-hw-gt-debug 检查当前 SmartBERT通道的两次 PRBS 读数，核对速率、码型和锁定连续性，判断采样位数是否足以支撑目标误码率。`。从技能目录打开[比较一个 PRBS 计数窗](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 官方文档依据

[SmartDebug SmartBERT](https://onlinedocs.microchip.com/oxy/GUID-7A1C7D25-908D-4003-9212-0CE8E7EF5F1C-en-US-3/GUID-D0F17CF4-39DC-483C-B972-D334B2C4D103.html) · [SmartDebug Eye Monitor](https://onlinedocs.microchip.com/oxy/GUID-7A1C7D25-908D-4003-9212-0CE8E7EF5F1C-en-US-3/GUID-02751527-3D64-4D41-B266-027EBC7C853F.html)
