# SD-SDI 接口设计

## 模块边界

示例 `sdi_sd_demux` 接收已由 SDI 核恢复的标清字流。确认 525/625 行、场序及 4:2:2 分量位置。

## 位宽与参数

常见 270 Mbit/s 模式下，本例每个有效节拍推进一个 10 位字；当 IP 输出复用宽总线或使用 CE 时，按其频率与节拍换算。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sdi_word_clk / i_sdi_word_ce | 输入，各 1 位 | 上升沿且 CE 高接受一个 10 位字。 |
| i_sdi_word / o_sdi_sample_valid | 输入 10 位/输出 1 位 | 从复用字流中抽取活动样本，锁定及有效区内才置高。 |

</div>

## 功能实现

先从 SAV/EAV 定位有效区和场，再按色度/亮度交织顺序拆字，明确 EDH 由哪个组件处理。

## 输入组合与预期效果

- 输入合法 SAV 后送已知 Cb、Y、Cr、Y；检查行首色度相位。CE=0 插在两字之间时保持解复用索引。

参考：[AMD UHD-SDI 数据流映射](https://docs.amd.com/r/en-US/v_smpte_uhdsdi/Core-Overview) · [RX 子系统配置](https://docs.amd.com/r/en-US/pg290-v-smpte-uhdsdi-rx-ss/Core-Configuration-Tab)。
