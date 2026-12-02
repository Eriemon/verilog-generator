# RTL 设计规格

# i2s_tx

## 模块功能

i2s_tx 是标准 I2S（Inter-IC Sound）主发送端：从 i_clk 分频产生 BCLK，把并行的一对左右声道样本串行成 SD，并给出 50% 占空比的 WS。帧长固定 64 个 BCLK：WS 低为左声道、高为右声道，每个声道占 32 位槽；WS 切换后的第 1 个 BCLK 是 MSB 前的延迟位（SD=0），随后按 MSB 优先输出 C_SAMPLE_BITS 位样本，槽内其余位补零。发送端在 BCLK 下降沿更新 WS 与 SD，对端在上升沿采样，因此数据在采样沿前后各保持半个 BCLK 周期。样本经一级缓冲在帧边界装载；帧边界上没有新样本时重复上一帧并输出一个欠载脉冲。

## 实现目标

- 目标：fpga


## 总线接口契约

| 接口 | 协议 | 角色 | 事务成立条件 | 配置及边界 |
|:---:|:---:|:---:|:---:|:---:|
| i2s_tx_link | I2S | master-transmitter | 每帧 64 个 BCLK；本模块驱动 BCLK 与 WS，在 BCLK 下降沿更新 WS/SD，对端在上升沿采样。WS 低为左声道、高为右声道，MSB 在 WS 切换后第 2 个 BCLK 的上升沿被采到；每个声道槽 32 位，样本左对齐，其余位补零。 | clock：i_clk |


## 配置参数

| 参数 | 默认值与范围 | 功能与硬件影响 |
|:---:|:---:|:---:|
| C_SAMPLE_BITS | 16（范围 8..24） | 每个声道的有效样本位数。i_audio_left/i_audio_right 的宽度、帧内有效位个数与槽尾补零位数；帧长固定 64 个 BCLK 不变 |
| C_BCLK_DIV | 4（范围 偶数 2..1024） | 一个 BCLK 周期包含的 i_clk 周期数。BCLK 频率与帧率 fs=i_clk 频率/(64*C_BCLK_DIV)；只改变时间尺度，不改变位序和占空比 |


## 信号接口

| 信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| i_clk | input 1 | 系统时钟，分频产生 BCLK 并驱动全部寄存器。上升沿采样输入并更新输出；BCLK 周期为 C_BCLK_DIV 个 i_clk 周期。类型 clock，时钟域 i_clk，采样 posedge，有效值 both |
| i_rst_n | input 1 | 同步低有效复位。上升沿采样；为低时清零分频计数、帧位计数、帧移位寄存器、样本缓冲与全部输出，优先于样本采集。类型 reset，时钟域 i_clk，采样 posedge，有效值 low |
| i_audio_left | input C_SAMPLE_BITS（默认 16 位） | 左声道样本，二进制补码，MSB 先发。i_audio_valid 为高的沿写入样本缓冲；被采用的样本在之后的帧边界移出。类型 data，时钟域 i_clk，采样 posedge，有效值 data |
| i_audio_right | input C_SAMPLE_BITS（默认 16 位） | 右声道样本，二进制补码，MSB 先发。与 i_audio_left 同拍写入同一缓冲，二者总是一起提交。类型 data，时钟域 i_clk，采样 posedge，有效值 data |
| i_audio_valid | input 1 | 样本写使能。为高的沿把左右样本写入缓冲并置待发标志（覆盖尚未发出的旧样本）；与帧边界同拍时新样本留给下一帧。类型 control，时钟域 i_clk，采样 posedge，有效值 high |
| o_i2s_bclk | output 1 | I2S 位时钟 BCLK，占空比固定 50%。分频计数到 C_BCLK_DIV-1 时置高、到 C_BCLK_DIV/2-1 时置低；下降沿同时更新 WS/SD，对端在上升沿采样。类型 clock，时钟域 i_clk，采样 posedge，有效值 both |
| o_i2s_ws | output 1 | 字选择 WS：低为左声道，高为右声道。在 BCLK 下降沿更新；帧内第 0..31 个 BCLK 为低、第 32..63 个为高，每段 32 个 BCLK。类型 control，时钟域 i_clk，采样 posedge，有效值 high |
| o_i2s_sd | output 1 | I2S 串行数据，MSB 先发。在 BCLK 下降沿更新并保持整个 BCLK 周期；对端在上升沿采样。类型 data，时钟域 i_clk，采样 posedge，有效值 data |
| o_frame_stb | output 1 | 帧边界指示。帧首 BCLK 下降沿所在的 i_clk 沿起输出 1 个 i_clk 周期的高脉冲，其余拍为低。类型 status，时钟域 i_clk，采样 posedge，有效值 high |
| o_underrun | output 1 | 欠载指示。帧边界上没有待发样本时输出 1 个 i_clk 周期的高脉冲，同时本帧重复上一帧的样本。类型 status，时钟域 i_clk，采样 posedge，有效值 high |


## 功能实现

1. **分频与 BCLK 产生**（sequential）。输入：i_clk, i_rst_n, C_BCLK_DIV。div_cnt 在 0..C_BCLK_DIV-1 循环：等于 C_BCLK_DIV-1 时归零并拉高 o_i2s_bclk；等于 C_BCLK_DIV/2-1 时拉低 o_i2s_bclk 并在同一沿推进帧位。BCLK 周期为 C_BCLK_DIV 个 i_clk、占空比 50%。 驱动或更新：o_i2s_bclk, div_cnt。
2. **帧位计数与 WS**（sequential）。输入：i_clk, i_rst_n。bit_idx 在 0..63 循环，只在 BCLK 下降沿推进，复位值为 63 使第一个下降沿即帧边界。新帧位大于等于 32 时 o_i2s_ws 为高，否则为低。 驱动或更新：bit_idx, o_i2s_ws。
3. **样本缓冲与帧寄存器**（sequential）。输入：i_audio_left, i_audio_right, i_audio_valid。i_audio_valid 为高时把左右样本写入 sample_left/sample_right 并置 sample_pending。帧边界上若 sample_pending 为 1，把缓冲排成帧寄存器 frame_data 并清 sample_pending；否则保持 frame_data 不变（重复上一帧）。采集在帧边界处理之后执行，因此同拍新样本只影响下一帧。 驱动或更新：sample_left, sample_right, sample_pending, frame_data。
4. **帧装载与串行输出**（sequential）。输入：frame_data, bit_idx。帧边界上把 frame_data 装入移位寄存器 shift_reg 并输出延迟位 0；frame_data 独立保持整帧不变，因此无新样本时下一帧重复同样的位序列。其余每个 BCLK 下降沿把 shift_reg 最高位送 o_i2s_sd 并左移一位；frame_data 的位映射为：左样本占用最高 C_SAMPLE_BITS 位、右样本占用第 31..(32-C_SAMPLE_BITS) 位，延迟位与槽尾补零固定为 0。 驱动或更新：o_i2s_sd, shift_reg。
5. **帧与欠载指示**（sequential）。输入：bit_idx, sample_pending。o_frame_stb 与 o_underrun 每个 i_clk 沿先清 0；帧边界拍把 o_frame_stb 置 1，若该拍没有待发样本则同时把 o_underrun 置 1。两路都只保持 1 个 i_clk 周期。 驱动或更新：o_frame_stb, o_underrun。

## 时钟与复位

全部寄存器在 i_clk 上升沿更新。i_rst_n 为同步低有效复位：在上升沿采样，为低时把分频计数清零、BCLK/WS/SD/帧指示/欠载全部置低、帧位计数置 63、帧移位寄存器与样本缓冲清零。复位释放后分频从 0 开始计数，第一个帧边界出现在复位释放后的第 2 个 i_clk 上升沿（即第一个 BCLK 下降沿）；若此时没有样本，该帧输出全零并置 o_underrun。

## 逐周期行为

每个 i_clk 上升沿按顺序处理：(1) i_rst_n 为低则全部状态与输出清零；(2) 分频计数等于 C_BCLK_DIV-1 时归零并置 BCLK 为高；等于 C_BCLK_DIV/2-1 时置 BCLK 为低，并在同一沿推进帧位；(3) 帧位推进时，若当前位为 63 则回到 0、WS 清低、SD 输出延迟位 0、o_frame_stb 置 1，并在有待发样本时用缓冲更新帧寄存器 frame_data、清待发标志，否则置 o_underrun 并保留 frame_data；两种情况下都用 frame_data 重新装载移位寄存器；(4) 否则帧位加 1，WS 由新帧位（大于等于 32 为高）决定，SD 由移位寄存器最高位给出并左移一位；(5) 最后处理样本采集：i_audio_valid 为高时写入左右样本并置待发标志。由于采集在帧边界之后处理，与帧边界同拍到达的样本只对下一帧生效。

## 约束

- C_SAMPLE_BITS 取 8..24。标准 I2S 每声道 32 个 BCLK，其中第 1 个是 MSB 前的延迟位、槽尾补零，故有效位不能超过 31；本设计取 24 为实际上限。
- C_BCLK_DIV 必须为不小于 2 的偶数，保证 BCLK 半周期为整数个 i_clk 且占空比 50%。
- 帧长固定 64 个 BCLK，WS 低/高各 32 个 BCLK，不存在可变槽长配置。
- 默认 C_BCLK_DIV=4 配 12.288 MHz i_clk 时 BCLK=3.072 MHz、fs=48 kHz。
- 样本缓冲只有一级：同一帧内多次有效采样以最后一次为准，被覆盖的样本不再输出。

## 边界情况

复位释放后第一帧若缓冲为空，输出全零并置 o_underrun；帧边界与 i_audio_valid 同拍时，该帧仍按无新样本处理（必要时置欠载），新样本从下一帧开始生效；连续两帧没有新样本时第二帧重复第一帧的位序而不清零；C_SAMPLE_BITS=24 时槽尾补零为 7 位；C_BCLK_DIV=2 时 BCLK 高低各只有 1 个 i_clk。

## 模型场景 full_frame

共 272 拍。图中列出输入变化和验收采样点，列间时长以拍号差为准。预期输出只在指定拍有效，阴影表示该拍未指定检查值。

完整一帧：左声道 0xA5C3、右声道 0x5A3C 依次移出（帧首延迟位为 0，槽尾补零）。第 259 拍在帧边界同时给出新样本 0x1111/0x2222：本帧仍报告欠载并重复旧样本，新样本留到下一帧。

第 2 拍首次改变输入，`i_rst_n=1`、`i_audio_valid=1`、`i_audio_l=42435`、`i_audio_r=23100`。

<div align="center">

![cases/full_frame-1](<media/6d8d1e287e12aae1-full_frame-1.svg>)

</div>


[WaveJSON](<media/2feca6e62da796b5-full_frame-1.json>)


<div align="center">

![cases/full_frame-2](<media/5ef2f6be00d89d20-full_frame-2.svg>)

</div>


[WaveJSON](<media/ec2f8c3bb807faa0-full_frame-2.json>)


- 第 3 拍应观察到 `o_i2s_bclk=0`、`o_i2s_ws=0`、`o_i2s_sd=0`、`o_frame_stb=1`、`o_underrun=0`。
- 第 5 拍应观察到 `o_i2s_bclk=1`。
- 第 7 拍应观察到 `o_i2s_sd=1`、`o_i2s_ws=0`、`o_i2s_bclk=0`。
- 第 11 拍应观察到 `o_i2s_sd=0`。
- 第 67 拍应观察到 `o_i2s_sd=1`。
- 第 131 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=0`。
- 第 135 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=0`。
- 第 139 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=1`。
- 第 195 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=0`。
- 第 259 拍应观察到 `o_i2s_bclk=0`、`o_i2s_ws=0`、`o_i2s_sd=0`、`o_frame_stb=1`、`o_underrun=1`。
- 第 263 拍应观察到 `o_i2s_sd=1`、`o_i2s_ws=0`。


## 模型场景 narrow_word

共 212 拍。图中列出输入变化和验收采样点，列间时长以拍号差为准。预期输出只在指定拍有效，阴影表示该拍未指定检查值。

参数取 C_SAMPLE_BITS=8、C_BCLK_DIV=2：复位后首帧无样本，第 129 拍起的第二帧发送 0x96/0x69；BCLK 半周期只剩 1 个 i_clk，帧长仍为 128 个 i_clk。

第 1 拍首次改变输入，`i_rst_n=1`、`i_audio_valid=1`、`i_audio_l=150`、`i_audio_r=105`。

<div align="center">

![cases/narrow_word-1](<media/4697940e151d6d4f-narrow_word-1.svg>)

</div>


[WaveJSON](<media/c0f79d53a0d036c8-narrow_word-1.json>)


<div align="center">

![cases/narrow_word-2](<media/0f9d1ded9f435940-narrow_word-2.svg>)

</div>


[WaveJSON](<media/260933aadd0ddb46-narrow_word-2.json>)


本例配置为 `C_SAMPLE_BITS=8`、`C_BCLK_DIV=2`。

- 第 1 拍应观察到 `o_i2s_bclk=0`、`o_i2s_ws=0`、`o_i2s_sd=0`、`o_frame_stb=1`、`o_underrun=1`。
- 第 2 拍应观察到 `o_i2s_bclk=1`。
- 第 129 拍应观察到 `o_i2s_bclk=0`、`o_i2s_ws=0`、`o_i2s_sd=0`、`o_frame_stb=1`、`o_underrun=0`。
- 第 131 拍应观察到 `o_i2s_sd=1`、`o_i2s_ws=0`。
- 第 133 拍应观察到 `o_i2s_sd=0`、`o_i2s_ws=0`。
- 第 193 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=0`。
- 第 195 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=0`。
- 第 197 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=1`。
- 第 209 拍应观察到 `o_i2s_ws=1`、`o_i2s_sd=1`。


## 帧首左声道位映射与整帧位表

**对应功能**　WS 拉低后的延迟位、MSB 优先的左声道、槽尾补零与整帧 64 位分配

**进入场景前**　帧首 BCLK 下降沿已装载左声道 0xA5C3 与右声道 0x5A3C。

**施加的输入**　C_SAMPLE_BITS=16、C_BCLK_DIV=4 的稳态帧；图中放大前 10 个 BCLK，即延迟位与 L15..L7。

**读图与效果**　第 0 个 BCLK 的 SD 是延迟位 0，第 1 个 BCLK 起依次输出 L15、L14…；WS 在整个左声道槽保持低。下方整帧位表列出 64 个 BCLK 的 WS 电平和 SD 来源，右声道从第 33 个 BCLK 开始。


<div align="center">

![left_word](<media/8fd8b118714bb50a-left_word.svg>)

</div>


[WaveJSON](<media/6da0282d85fd6246-left_word.json>)


```text
f        0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
WS       0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
SD       0  L15  L14  L13  L12  L11  L10   L9   L8   L7   L6   L5   L4   L3   L2   L1

f       16   17   18   19   20   21   22   23   24   25   26   27   28   29   30   31
WS       0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
SD      L0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0

f       32   33   34   35   36   37   38   39   40   41   42   43   44   45   46   47
WS       1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
SD       0  R15  R14  R13  R12  R11  R10   R9   R8   R7   R6   R5   R4   R3   R2   R1

f       48   49   50   51   52   53   54   55   56   57   58   59   60   61   62   63
WS       1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
SD      R0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
```

## 右声道槽起始与 WS 切换

**对应功能**　WS 在第 32 个 BCLK 拉高；右声道 MSB 比 WS 切换晚一个 BCLK

**进入场景前**　左声道槽已发送完毕，第 30、31 个 BCLK 为补零。

**施加的输入**　C_SAMPLE_BITS=16；窗口取第 30..39 个 BCLK，右声道样本 0x5A3C。

**读图与效果**　第 32 个 BCLK 的 WS 已为高而 SD 仍是延迟位 0，第 33 个 BCLK 才输出 R15，对端因此要在 WS 切换后的第 2 个 BCLK 上升沿采到 MSB。


<div align="center">

![right_word](<media/f43aedde157e3f38-right_word.svg>)

</div>


[WaveJSON](<media/ff9c396a6106b43b-right_word.json>)


```text
f       30   31   32   33   34   35   36   37   38   39
WS       0    0    1    1    1    1    1    1    1    1
SD       0    0    0  R15  R14  R13  R12  R11  R10   R9
```

## BCLK 相位与 SD/WS 更新沿

**对应功能**　BCLK 由 i_clk 分频；下降沿更新 SD/WS，上升沿为对端采样点

**进入场景前**　稳态的 BCLK 低相位开始：div_cnt=3 且 BCLK=0。

**施加的输入**　C_BCLK_DIV=4；窗口内正跨过帧位 16 到 17，左声道最低位 L0=1 之后进入补零区。

**读图与效果**　div_cnt 从 3 归零时 BCLK 拉高并保持 2 个 i_clk；div_cnt 到 1 时 BCLK 拉低并同时把 SD 从 1 改为 0。对端在 BCLK 上升沿采到的 WS/SD 在整个高相位保持不变。


<div align="center">

![bclk_phase](<media/217697abfaab4550-bclk_phase.svg>)

</div>


[WaveJSON](<media/a72f2f29db0a9c7a-bclk_phase.json>)


```text
沿序      0    1    2    3    4    5    6    7
div_cnt   3    0    1    2    3    0    1    2
BCLK      0    1    1    0    0    1    1    0
SD        1    1    1    0    0    0    0    0
说明            ↑上升沿   ↑下降沿：SD 由 L0 变为补零 0
```

## 复位后无样本的首帧

**对应功能**　同步复位、首帧欠载与全零输出、帧内到达的样本不影响本帧

**进入场景前**　复位后缓冲为空；第 0、1 拍 i_rst_n 为低。

**施加的输入**　第 2 拍释放复位，第 8 拍给出一个样本 0xA5C3/0x5A3C，此时首帧已发送到第 2 个位周期。

**读图与效果**　第 3 拍帧边界同时置 o_frame_stb 与 o_underrun，SD 保持 0；第 5 拍 BCLK 上升；第 7、13 拍的 SD 仍为 0，说明第 8 拍到达的样本没有插入当前帧。


<div align="center">

![no_sample_first](<media/c38a677cc6e37f60-no_sample_first.svg>)

</div>


[WaveJSON](<media/727ac1d82b2d5db1-no_sample_first.json>)


- 第 0 拍应观察到 `o_i2s_bclk=0`、`o_i2s_ws=0`、`o_i2s_sd=0`、`o_frame_stb=0`、`o_underrun=0`。
- 第 3 拍应观察到 `o_i2s_bclk=0`、`o_i2s_ws=0`、`o_i2s_sd=0`、`o_frame_stb=1`、`o_underrun=1`。
- 第 7 拍应观察到 `o_i2s_bclk=0`、`o_i2s_sd=0`、`o_i2s_ws=0`。
- 第 13 拍应观察到 `o_i2s_bclk=1`、`o_i2s_sd=0`、`o_i2s_ws=0`。
