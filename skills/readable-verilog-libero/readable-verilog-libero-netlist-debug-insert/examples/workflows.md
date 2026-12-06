# Microchip Libero SoC · 实际探针配置与不匹配反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：两路信号各有名字，却指到了同一个物理测点

先把实现网名、封装管脚和板上可测位置放在同一行；若两个逻辑名最终映到同一封装脚，应在提交增量布线之前退回重选。即使目标工具允许占用既有 I/O，也要按本次已确认的空闲清单核对。

在本技能目录运行此例：

```shell
python scripts/check_probe_pins.py examples/probe-plan.json examples/probe-readback.json
```

- **判断与复验**　只需观察寄存器时，先确认所选操作究竟是 Live Probe、Active Probe 还是 Probe Insertion。最后一种改变布线并可能触发重新编程；任务只授权分析时，停在预览与读回。
- **交付证据**　区分管脚映射匹配、增量布线完成、器件重新编程和外部采集四项结果。

## 演练：检查观测网与封装管脚

1. 在本技能的 `examples` 目录运行。教学数据用 `SPARE_A`、`SPARE_B` 表示经确认可用的两路外测点；实际任务须替换为目标板封装管脚。

```shell
python ../scripts/check_probe_pins.py probe-plan.json probe-readback.json
```

2. [计划清单](probe-plan.json)与[读回清单](probe-readback.json)按网名对应。[脚本](../scripts/check_probe_pins.py)应返回 `pins_match: true`。将 `frame_valid` 的读回管脚改为 `SPARE_A`，应报告管脚冲突和映射差异，非零退出。
3. 只有读回映射时交付配置证据。需要证明板上可见性时，另附目标板、测点、重新编程结果与实测波形。
