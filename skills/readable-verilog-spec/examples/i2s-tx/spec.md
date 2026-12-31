# RTL 设计规格

# 双声道 I²S 主发送器　i2s_tx

## 引言

本例说明如何把同时到达的左右声道样本变成连续的串行音频帧。发送端提供位时钟与字选择信号，接收端按位时钟上升沿取数。示例只涉及数字接口和逻辑时序。

## 模块概述

### 功能描述

每帧含左右两个 32 位时隙。时隙首位为零，下一位开始传输补码样本的最高位，低位发完后补零。单级缓冲把系统时钟域内的提交动作和帧边界分开。

### 主要技术指标

**表 1　主要技术指标**

| 项目 | 技术指标 |
|:---:|:---:|
| 样本格式 | 双声道，8 至 24 位补码，默认 16 位 |
| 位时钟 | 系统时钟偶数分频，稳态占空比 50% |
| 一帧 | 64 个 BCLK，左右声道各 32 位 |
| 有效载荷 | 每帧两份样本，最高位先行 |
| 空缓冲 | 重复上一帧，复位后首次欠载发送零 |
| 示例帧率 | 系统时钟 12.288 MHz、四分频时为 48 kHz |


### 实现目标

- 目标：fpga
- 仿真软件：iverilog

### 总体架构

图中从左至右依次为输入信号、功能块和更新对象。同名信号表示同一条连接。

![模块架构](<media/f0da2c3cffd3de1b-architecture-1.svg>)

**图 1　i2s_tx 功能块与信号连接**

![模块架构](<media/d4473f6b303fe61f-architecture-2.svg>)

**图 2　i2s_tx 功能块与信号连接**

## 接口定义

### 总线接口

**表 2　总线接口**

| 接口 | 协议 | 角色 | 事务成立条件 | 配置及边界 |
|:---:|:---:|:---:|:---:|:---:|
| i2s_tx_link | I2S | master-transmitter | 发送端在 BCLK 下降沿更新 WS 和 SD，接收端在上升沿采样。WS 切换后先采一位零，再采新声道最高位。 | clock：i_clk |


### 配置参数

**表 3　配置参数**

| 参数 | 默认值与范围 | 功能与硬件影响 |
|:---:|:---:|:---:|
| C_SAMPLE_BITS | 16（范围 8 至 24） | 单声道有效位数。决定两路输入位宽和时隙尾部补零长度。 |
| C_BCLK_DIV | 4（范围 2 至 1024 的偶数） | 位时钟分频比。决定半周期计数终值与帧率，不改变每帧的位数。 |


### 信号接口

**表 4　模块信号接口**

| 信号名称 | 方向 | 位宽（bit） | 功能说明与采样条件 |
|:---:|:---:|:---:|:---|
| i_clk | Input | 1 | 系统时钟，分频产生 BCLK 并驱动全部寄存器。上升沿采样输入并更新输出；BCLK 周期为 C_BCLK_DIV 个 i_clk 周期。 |
| i_rst_n | Input | 1 | 同步低有效复位（i_clk 上升沿，低电平有效）。上升沿采样；为低时清零分频计数、帧位计数、帧移位寄存器、样本缓冲与全部输出，优先于样本采集。 |
| i_audio_left | Input | C_SAMPLE_BITS（默认 16 位） | 左声道样本，二进制补码，MSB 先发（i_clk 上升沿）。i_audio_valid 为高的沿写入样本缓冲；被采用的样本在之后的帧边界移出。 |
| i_audio_right | Input | C_SAMPLE_BITS（默认 16 位） | 右声道样本，二进制补码，MSB 先发（i_clk 上升沿）。与 i_audio_left 同拍写入同一缓冲，二者总是一起提交。 |
| i_audio_valid | Input | 1 | 样本写使能（i_clk 上升沿，高电平有效）。非复位上升沿有效时同时锁存左右样本。帧边界同拍提交的样本留给下一帧，重复写入覆盖尚未发送的数据。 |
| o_i2s_bclk | Output | 1 | I2S 位时钟 BCLK，占空比固定 50%（上升沿）。稳态每半个分频周期翻转一次。复位后从低电平启动，首帧装载时保持低电平。 |
| o_i2s_ws | Output | 1 | 声道选择（i_clk 上升沿）。帧位 0 至 31 为低，对应左声道。帧位 32 至 63 为高，对应右声道。帧首和换声道时同时输出延迟位。 |
| o_i2s_sd | Output | 1 | I2S 串行数据，MSB 先发（i_clk 上升沿）。在 BCLK 下降沿更新并保持整个 BCLK 周期；对端在上升沿采样。 |
| o_frame_stb | Output | 1 | 帧边界指示（i_clk 上升沿，高电平有效）。内部帧位进入 0 时置高一个系统时钟周期。复位后第一次装载也产生该脉冲。 |
| o_underrun | Output | 1 | 欠载指示（i_clk 上升沿，高电平有效）。帧边界上没有待发样本时输出 1 个 i_clk 周期的高脉冲，同时本帧重复上一帧的样本。 |


### 时钟与复位

所有时序逻辑在 i_clk 上升沿更新。同步复位 i_rst_n 为低时优先清零分频计数、缓冲、待发标志、帧寄存器及全部输出，帧位索引置 63。释放后的第 D/2 个上升沿装载帧位 0，D 表示 C_BCLK_DIV。

## 设计原理


### 位时钟分频

输入：i_clk、i_rst_n、C_BCLK_DIV。更新：div_cnt、o_i2s_bclk。

设系统时钟频率为 F，分频比为 D。位时钟频率为 F / D，帧率为 F / (64 × D)。计数器从 0 数到 D−1 后回零。在旧值为 D/2−1 时拉低 BCLK 并推进帧位，在 D−1 时拉高 BCLK。

### 帧位与声道选择

输入：i_clk、i_rst_n、div_cnt。更新：bit_idx、o_i2s_ws。

内部位推进时，令 f = (bit_idx + 1) mod 64，并把 f 寄存回 bit_idx。若 f ≥ 32 则 WS 为高。定义 j = f mod 32 为时隙内的位置，j = 0 为延迟位。

### 待发样本与帧选择

输入：i_clk、i_rst_n、i_audio_valid、i_audio_left、i_audio_right、div_cnt、bit_idx。更新：sample_left、sample_right、sample_pending、frame_data。

帧首若旧 sample_pending 为 1，采用旧缓冲，否则复用 frame_data。有效输入总是覆盖两个缓冲，包括帧首同拍。无新写入时只在帧首清除待发标志。

### 帧装载与移位

输入：i_clk、i_rst_n、frame_data、sample_left、sample_right、sample_pending、bit_idx、div_cnt。更新：shift_reg、o_i2s_sd。

令 W 为 C_SAMPLE_BITS。单个时隙由一位零、W 位样本和 31−W 位零组成。完整帧按左、右顺序拼接。j 在 1 至 W 时发送当前声道的第 W−j 位，其他位置发送零。

```text
// 串行移位结构，无多级算术流水线
// 以下操作仅在内部位推进使能有效时执行
if bit_idx == 63:
    word ← pending ? pack(left, right) : frame_data
    frame_data ← word
    SD ← word[63]
    shift_reg ← word << 1
else:
    SD ← shift_reg[63]
    shift_reg ← shift_reg << 1
```

帧首的装载和 SD 取位共用同一份选中数据，避免把旧帧误发到下一帧。

### 帧脉冲与欠载

输入：i_clk、i_rst_n、div_cnt、bit_idx、sample_pending。更新：o_frame_stb、o_underrun。

帧首产生 o_frame_stb。若沿前无待发样本，同拍产生 o_underrun。下一系统时钟沿撤销两个脉冲，串行发送照常继续。

## 时序说明

所有判断使用沿前寄存值。先用旧待发标志决定本帧选取的样本，再处理同拍输入。帧首和欠载指示只保持一个系统时钟周期。启动时 BCLK 已经为低，首次装载没有引脚下降跳变。稳态在下降沿更新 WS 和 SD，在上升沿读取。

波形中的阴影表示该拍未指定数值或数值未知。


### o_i2s_ws、o_underrun、o_i2s_bclk 的输出检查

16 位左右样本与边界同拍提交

- 配置：`C_SAMPLE_BITS=16`、`C_BCLK_DIV=4`。
- 输入：第 259 拍，`i_audio_valid=1`、`i_audio_left=4369`、`i_audio_right=8738`。


![cases/full_frame-1](<media/9b952a5d811b06c6-full_frame-1.svg>)

**图 3　o_i2s_ws、o_underrun、o_i2s_bclk 的输出检查**

第 259 拍应观察到 `o_i2s_ws=0`、`o_underrun=1`、`o_i2s_bclk=0`。对照第 195 拍：`o_i2s_ws=1`。

[WaveJSON](<media/4feed25bd91b6d6a-full_frame-1.json>)

[完整激励与检查点 · 272 拍](<media/b51aa39ee7cdc020-full_frame.json>)


### o_i2s_sd、o_i2s_ws 的输出检查

最小分频比下的 8 位样本

- 配置：`C_SAMPLE_BITS=8`、`C_BCLK_DIV=2`。
- 输入：第 131 拍，`i_rst_n=1`、`i_audio_valid=0`、`i_audio_left=0`。


![cases/narrow_word-1](<media/baa2ffcfc87621d7-narrow_word-1.svg>)

**图 4　o_i2s_sd、o_i2s_ws 的输出检查**

第 131 拍应观察到 `o_i2s_sd=1`、`o_i2s_ws=0`。对照第 129 拍：`o_i2s_sd=0`。

[WaveJSON](<media/7df6cb9489faabc6-narrow_word-1.json>)

[完整激励与检查点 · 212 拍](<media/cc6b02c4be86b8bf-narrow_word.json>)


### 左声道的首位延迟

帧首 BCLK 下降沿已装载左声道 0xA5C3 与右声道 0x5A3C。C_SAMPLE_BITS=16、C_BCLK_DIV=4 的稳态帧；图中放大前 10 个 BCLK，即延迟位与 L15..L7。


![left_word](<media/8fd8b118714bb50a-left_word.svg>)

**图 5　WS 拉低后的延迟位、MSB 优先的左声道、槽尾补零与整帧 64 位分配**

如图 5 所示，第 0 位为零，第 1 至 16 位为左样本的第 15 至 0 位，第 17 至 31 位补零。右声道从帧位 32 的延迟位开始。

[WaveJSON](<media/0bdbe55edc99a742-left_word.json>)


### 右声道槽起始与 WS 切换

左声道槽已发送完毕，第 30、31 个 BCLK 为补零。C_SAMPLE_BITS=16；窗口取第 30..39 个 BCLK，右声道样本 0x5A3C。


![right_word](<media/f43aedde157e3f38-right_word.svg>)

**图 6　WS 在第 32 个 BCLK 拉高；右声道 MSB 比 WS 切换晚一个 BCLK**

如图 6 所示，第 32 个 BCLK 的 WS 已为高而 SD 仍是延迟位 0，第 33 个 BCLK 才输出 R15，对端因此要在 WS 切换后的第 2 个 BCLK 上升沿采到 MSB。

[WaveJSON](<media/6fc300f4d2d2f854-right_word.json>)


### BCLK 相位与 SD/WS 更新沿

稳态的 BCLK 低相位开始：div_cnt=3 且 BCLK=0。C_BCLK_DIV=4；窗口内正跨过帧位 16 到 17，左声道最低位 L0=1 之后进入补零区。


![bclk_phase](<media/217697abfaab4550-bclk_phase.svg>)

**图 7　BCLK 由 i_clk 分频；下降沿更新 SD/WS，上升沿为对端采样点**

如图 7 所示，div_cnt 从 3 归零时 BCLK 拉高并保持 2 个 i_clk；div_cnt 到 1 时 BCLK 拉低并同时把 SD 从 1 改为 0。对端在 BCLK 上升沿采到的 WS/SD 在整个高相位保持不变。

[WaveJSON](<media/cbb4a73518363689-bclk_phase.json>)


### 复位后无样本的首帧

复位后缓冲为空；第 0、1 拍 i_rst_n 为低。第 2 拍释放复位，第 8 拍给出一个样本 0xA5C3/0x5A3C，此时首帧已发送到第 2 个位周期。


![no_sample_first](<media/4a0f6e406146e065-no_sample_first.svg>)

**图 8　同步复位、首帧欠载与全零输出、帧内到达的样本不影响本帧**

如图 8 所示，第 3 拍帧边界同时置 o_frame_stb 与 o_underrun，SD 保持 0；第 5 拍 BCLK 上升；第 7、13 拍的 SD 仍为 0，说明第 8 拍到达的样本没有插入当前帧。

[WaveJSON](<media/40a0999bba459958-no_sample_first.json>)

[完整激励与检查点 · 14 拍](<media/712709b6ea55a64d-no_sample_first.json>)


## 边界条件与约束

- 首帧没有样本时两个声道都为零。
- 帧首同拍写入不消除当前欠载。
- W 为 24 时每个时隙尾部仍补 7 位零。D 为 2 时位时钟半周期只有一个系统时钟。
- W 与 D 均为整数，D 必须为偶数。
- 输入有效时左右样本同时提交，接口没有反压。
- 一帧内多次提交时，只保留最后一次。

## 结论

一个帧边界只使用此前已经提交的左右样本。若每组样本都必须发送，上游应在相邻帧边界之间仅提交一次，并在目标边界前至少一个系统时钟沿完成提交。
