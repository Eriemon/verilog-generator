# 12G-SDI 接口设计

## 模块边界

示例 `sdi_12g_native_rx` 使用原生 SDI 接口；确认 8DS 或 16DS、时钟速率、CE 和有效视频映射。

## 位宽与参数

示例每 DS 10 位。8DS=80 位/组，16DS=160 位/组；不同配置的时钟/并行度须匹配，最终视频总线宽另按 PPC、色彩打包确定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sdi_ds_data / i_sdi_ds_crc_err | 输入，10×C_DS / C_DS 位 | 按相同 DS 编号打包数据与该流错误指示；C_DS 取已配置的 8 或 16。 |
| i_sdi_rx_clk / i_sdi_word_ce | 输入，各 1 位 | 在核给定接收域按 CE 推进。 |

</div>

## 功能实现

建立 DS 到颜色分量、像素组和行的映射，保留每流错误定位。接收端检测到参考时钟或格式变化时清理残余组后重新锁定。

## 输入组合与预期效果

- 在 16DS 配置只破坏一个 DS 的校验：记录对应槽的错误；切到 8DS 配置后应使用新的时钟和槽位映射。

参考：[AMD UHD-SDI 数据流映射](https://docs.amd.com/r/en-US/v_smpte_uhdsdi/Core-Overview) · [RX 子系统配置](https://docs.amd.com/r/en-US/pg290-v-smpte-uhdsdi-rx-ss/Core-Configuration-Tab)。
