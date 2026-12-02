# HD-SDI 接口设计

## 模块边界

示例 `sdi_hd_rx_adapter` 处理单链路高清 YCbCr 4:2:2 10 位。确认视频格式、1.485 Gbit/s 或其 1/1.001 版本及接收时钟。

## 位宽与参数

本例两条 10 位采样流，活动样本宽度 20 位/有效拍；每条流的 TRS 均按 10 位字解释。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sdi_y / i_sdi_c | 输入，各 10 位 | 在对应有效字节拍采样，按行位置解释交替色度。 |
| i_sdi_word_ce / i_sdi_trs_locked | 输入，各 1 位 | CE 高推进字；本例帧定位有效才输出画面。 |
| o_sdi_line_error | 输出，1 位 | 本地汇总行号或 CRC 异常，脉冲/粘滞由本例选脉冲。 |

</div>

## 功能实现

核对行号与 CRC 所在辅助区，按检测出的 F/V/H 还原行/场；对 1080i 等隔行模式单独验证场切换。

## 输入组合与预期效果

- 用相邻两行不同的 Y、C 图样检测分量互换；破坏一行 CRC，检查本地行错误与对应行关联。

参考：[AMD UHD-SDI 数据流映射](https://docs.amd.com/r/en-US/v_smpte_uhdsdi/Core-Overview) · [RX 子系统配置](https://docs.amd.com/r/en-US/pg290-v-smpte-uhdsdi-rx-ss/Core-Configuration-Tab)。
