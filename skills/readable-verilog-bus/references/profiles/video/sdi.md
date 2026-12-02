# SDI 接口设计

## 模块边界

示例 `sdi_tx_mapper` 面向 SMPTE TX IP 的并行视频字边界。选定 SD/HD/3G/6G/12G、扫描方式、3G Level A/B（适用时）和 IP 已经承担的映射、CRC、ANC、扰码及串行化。

## 位宽与参数

HD-SDI 示例为 10 位 Y 与 10 位 C 两条同步采样流，合计 20 位；其它制式和 IP 并行度可能暴露更多 10 位流。记录流数、次序、CE 节拍，不从串行线速直接推算引脚位数。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sdi_word_clk / i_sdi_ce | 输入，各 1 位 | 本例时钟沿且 CE 高推进一个并行字。 |
| i_sdi_y / i_sdi_c | 输入，各 10 位 | 示例为 4:2:2 分量字流，色度次序按映射确认。 |
| i_sdi_hblank / i_sdi_vblank / i_sdi_field | 输入，各 1 位 | 本地映射器的消隐/场状态；场标志解释依扫描制式。 |

</div>

## 功能实现

定义哪一层插入 SAV/EAV 及 XYZ 状态字，避免与 IP 内置插入重复。在接收侧先建立字/行锁定再交付活动视频。线驱动、均衡、参考时钟和 BNC 电气归板级。

## 输入组合与预期效果

- 对 10 位分量流检查 TRS 开头 3FF、000、000 和带保护位的 XYZ；H 区分 SAV 与 EAV，不把这些字作为活动像素。
- 间隔 CE=0 时不推进字序号；换制式或失锁后重新判定行/场边界。

参考：[AMD UHD-SDI RX 并行端口](https://docs.amd.com/r/en-US/pg205-v-smpte-uhdsdi/RX-Ports) · [原生视频侧信号](https://docs.amd.com/r/en-US/pg289-v-smpte-uhdsdi-tx-ss/Native-Video-VID_IO_IN-Interface-Signals)。
