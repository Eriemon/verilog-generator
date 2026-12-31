# 流水线自检　tb_sad4_pipeline.v

## 职责与接口

tb_sad4_pipeline 用 check_cycle 回放参考输入与期望值。case_id 和 cycle 定位场景及拍号。reset_level、accept、sample_a 和 sample_b 分别驱动复位、输入有效和两组像素。

## 实现与时序

时钟周期 10 ns。任务在下降沿设置输入，在下一上升沿后 1 ns 同时比对 expected_valid 与 expected_sad。匹配时输出 RVG_TRACE 记录实际端口值，场景之间由复位隔离。

## 边界与失败

即使结果无效也检查保持值。四态比较失败或运行超过 1000 ns 都触发 failed 事件，独立进程调用 Icarus 的 $finish_and_return 返回失败。

## 复现与验证

检查 burst、gap、flush 各有 7、7、9 条记录，最后应打印 PASS。对照 reports/simulation.txt 时按场景和拍号匹配。

在示例工程根目录执行以下命令。

```text
iverilog -g2001 -Wall -s tb_sad4_pipeline -o sim.vvp rtl/sad_abs_diff.v rtl/sad4_pipeline.v tb/tb_sad4_pipeline.v
vvp sim.vvp
```

<!-- source-sha256: 56f892f71f905a6e58bc419d319c930c7fd31e8adc759e0a20306329207ea634 -->
