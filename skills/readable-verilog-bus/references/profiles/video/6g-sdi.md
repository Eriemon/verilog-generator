# 6G-SDI 接口设计

## 模块边界

示例 `sdi_6g_stream_mapper` 在原生 SDI 核的分量流端进行 UHD 映射。指定格式、色度、采样深度以及 2SI 等实际采用的映射。

## 位宽与参数

本例使用八条 10 位流，包装数据 80 位；是否同时有效、每个端口的 CE 和时钟频率以 IP 配置为准。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sdi_ds_data | 输入，8×10 位 | 本例按 DS1 至 DS8 打包，约定 DS1 位于最低 10 位。 |
| i_sdi_ds_ce / i_sdi_format_locked | 输入，各 1 位 | 本例公共采样使能与格式锁定高有效。 |

</div>

## 功能实现

先做静态 DS 编号表，再把流号与行列位置对应。明确谁负责 CRC、ANC 及 payload ID。

## 输入组合与预期效果

- 给各 DS 同一拍施加由流号编码的不同样本，检查恢复的像素组位置；故意交换两槽应在已知图样中检出。

参考：[AMD UHD-SDI 数据流映射](https://docs.amd.com/r/en-US/v_smpte_uhdsdi/Core-Overview) · [RX 子系统配置](https://docs.amd.com/r/en-US/pg290-v-smpte-uhdsdi-rx-ss/Core-Configuration-Tab)。
