# Lattice · 比较一个 PRBS 计数窗

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。将同一 lane、码型、环回与计数周期的两次累积读数转录为 JSON。checked_bits 只计 checker 有效窗口内的位；若只能用线速和时间估算，应单独标明假设，不能混用无效训练时间。

- [observation.json](observation.json)

在 `start` 与 `end` 中记录通道线速 `rate_gbps`，单位为 Gbit/s。线速改变、失锁或计数重置后重新建立计数窗。

## 正常与失败用例

```shell
python scripts/check_prbs_window.py examples/observation.json --limit 1e-9
python scripts/check_prbs_window.py examples/observation.json --limit 1e-12
```

同一份 40 亿位、零误码的教学记录，在独立同分布位错误假设下，单侧 95% 上限约为 7.49×10⁻¹⁰。第一条满足目标，第二条因观测量不足而非零退出。

## 回到工程中复验

结果限于受测映像、器件和 lane；不把 ECP5 演示选项通用于所有 Radiant 或 iCEcube2 设计。 若窗口内有错误，脚本报告观察 BER，不把点估计解释成统计保证。失锁、计数回卷、模式或通道变化均要求重新起窗。

[检查器](../scripts/check_prbs_window.py)。
