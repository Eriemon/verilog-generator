# CSI-2 接口设计

## 模块边界

示例 csi2_raw10_rx 位于接收 PHY 和像素域之间，确认 VC、DT、分辨率、lane 映射、嵌入行与图像行的处理。

## 位宽与参数

传统包头 4 字节；长包 Word Count 以字节计。RAW10 四像素用 5 字节，输出 2 PPC 时有效数据 20 位；例用传统 2 位 VC，扩展 VC 按版本另定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_csi2_byte / i_csi2_valid | 入 8 位/入 1 位 | 本地去 lane 后的字节序列。 |
| o_csi2_pixels / o_csi2_pixels_valid | 出 20 位/出 1 位 | 本例每有效拍两个 10 位像素。 |
| o_csi2_frame_start / o_csi2_crc_error | 输出，各 1 位 | 解包后的边界/错误事件；与缓存交付策略配套。 |
| i_csi2_clk_p / i_csi2_clk_n / i_csi2_data_p / i_csi2_data_n | 输入，1/1/C_LANES/C_LANES 位 | 若 FPGA 内置经典转发时钟 [D-PHY](d-phy.md)，本例接两对数据及一对时钟。选择 [C-PHY](c-phy.md) 时改列 trio，不沿用该时钟对。 |

</div>

## 功能实现

先校验头部 ECC、DT/VC 与长度，再解打包；长包末检查载荷 CRC。若像素先于 CRC 交付，明确事后坏帧标记，不能承诺从未交付坏像素。

## 输入组合与预期效果

- RAW10 四个像素 0、1、2、3 的载荷为 00 00 00 00 E4，应按同顺序恢复。错误 VC 或嵌入数据行不能计为活动像素。

参考：[MIPI CSI-2](https://www.mipi.org/specifications/csi-2)。
