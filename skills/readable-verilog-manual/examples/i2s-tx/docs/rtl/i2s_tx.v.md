# 双声道发送器　i2s_tx.v

## 职责与接口

i2s_tx 在 i_clk 上升沿同步采样。i_rst_n 为低时清空缓冲和输出。i_audio_valid 为高时同时接收 i_audio_left 和 i_audio_right。o_i2s_bclk 提供位时钟，o_i2s_ws 区分左右声道，o_i2s_sd 先发最高位。o_frame_stb 标记帧首，o_underrun 标记这次装载缺少样本。

## 实现与时序

C_SAMPLE_BITS 决定每个声道的有效位数。32 位时隙扣除首位零和样本后，尾部补 PAD 位零。C_BCLK_DIV 是一个位周期占用的系统时钟数。计数达到 HALF_LAST 时推进一位并拉低位时钟，达到 PERIOD_LAST 时置高位时钟并回绕。bit_idx 从 63 跨到 0 时选取待发样本或上次帧，移位寄存器跳过已输出的首位。每次推进只更新串行输出和移位副本，完整帧仍可重放。

## 边界与失败

字长限 8 至 24 位，分频限 2 至 1024 的偶数。帧首只读取沿前的 sample_pending。同拍提交会留在缓冲中，不能消除当拍欠载。连续提交覆盖较早的待发值。

## 复现与验证

检查第 0 组第 259 拍的欠载脉冲，再查第 263 拍的数据位。该位仍是上一帧左声道的最高位 1。

在示例工程根目录执行以下命令。

```text
iverilog -g2001 -Wall -s tb_i2s_tx -o sim.vvp rtl/i2s_tx.v tb/tb_i2s_tx.v
vvp sim.vvp
```

<!-- source-sha256: 1636fa9803cf8269ab3910c58ce395b88d22b4e7bc3b2379f6189e94d3b7710e -->
