# TDM 接口设计

## 模块边界

示例 tdm_audio_rx 从 codec 接收，时钟和 FS 由对端提供。本例约定帧同步高脉冲后从指定的下一位起取第 0 槽 MSB；不同器件支持不同对齐方式。

## 位宽与参数

本例 8 槽、每槽 32 位、每样本 24 位 MSB 对齐。48 kHz 帧率且连续 BCLK 时，BCLK=8×32×48 kHz=12.288 MHz；SD 仅 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_tdm_bclk / i_tdm_fs / i_tdm_sd | 输入，各 1 位 | 本例按 BCLK 上升沿采样，FS 定位首槽。 |
| o_tdm_sample / o_tdm_slot / o_tdm_valid | 出 24 位 signed/出 3 位/出 1 位 | 每槽只提交一次并附槽号。 |

</div>

## 功能实现

计位与计槽分别推进，舍弃每槽低 8 位填充；对实际 FS 是同拍还是提前一拍、是否保留空槽与失步恢复写明判据。

## 输入组合与预期效果

- 给槽 0 和 7 不同的负/正样本，其余槽置零；核对每帧 8 次有效和下帧首槽，无一位或一槽漂移。

参考：[ADI 音频输入输出与 TDM 模式](https://wiki.analog.com/resources/tools-software/sigmastudiov2/targetintegration/targetapplication/audioiomodes)。
