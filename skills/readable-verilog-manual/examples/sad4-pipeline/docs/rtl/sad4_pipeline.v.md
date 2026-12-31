# 四路差值归约　sad4_pipeline.v

## 职责与接口

sad4_pipeline 在 i_clk 上升沿用 i_valid 接收 i_a 和 i_b 两个 32 位字。i_rst 同步高有效。o_valid 标记 o_sad 的 10 位结果。

## 实现与时序

通道 0 取最低字节，通道 3 取最高字节。四个 sad_abs_diff 实例并行寄存差值。reg_diff_valid 使能两组九位加法寄存器，reg_pair_valid 使能末级十位求和。每一级均在加法前补零保留进位。接收沿为 n，结果在 n+2 沿后可见。

## 边界与失败

复位清除所有级的有效标志和数据。输入无效会插入一个空拍，已经接收的事务仍向前推进。输出无效时保持上一次结果。下游无法暂停该流水线。

## 复现与验证

三组场景检查连续输出、空拍保持与复位清空。检查最大结果 1020 及其下一拍的有效零值，可发现丢失进位和错误使能。

在示例工程根目录执行以下命令。

```text
iverilog -g2001 -Wall -s tb_sad4_pipeline -o sim.vvp rtl/sad_abs_diff.v rtl/sad4_pipeline.v tb/tb_sad4_pipeline.v
vvp sim.vvp
```

<!-- source-sha256: 01483d7773cc4cc75ba3e0c2fb2f4f4a78024292910e2f08a6d025f223353a18 -->
