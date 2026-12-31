# 单路无符号绝对差　sad_abs_diff.v

## 职责与接口

sad_abs_diff 接收两个 8 位像素 i_a 和 i_b。i_clk 上升沿采样 i_rst 和 i_valid，寄存结果由 o_diff 输出。

## 实现与时序

同步高电平复位优先清零。其余周期仅在输入有效时写入。比较结果选择较大数作为被减数，较小数作为减数。两个操作数交换时结果相等，差值在 0 至 255 之间。

## 边界与失败

输入相等时有效结果是零。空拍保持旧的差值，因此父模块必须把有效位与该级寄存器同步传递。该子模块没有单独的输出有效引脚。

## 复现与验证

顶层连续输入场景同时包含两种减法方向。首组四路结果依次为 3、1、1、3，第 3 拍顶层应给出 8。

在示例工程根目录执行以下命令。

```text
iverilog -g2001 -Wall -s tb_sad4_pipeline -o sim.vvp rtl/sad_abs_diff.v rtl/sad4_pipeline.v tb/tb_sad4_pipeline.v
vvp sim.vvp
```

<!-- source-sha256: 9829c5cd00cfedefe955f718cd573e663f28c47a388d519cdf2df88a83503b2d -->
