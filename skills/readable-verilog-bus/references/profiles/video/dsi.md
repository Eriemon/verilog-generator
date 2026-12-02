# DSI 接口设计

## 模块边界

示例 dsi_display_host 使用 DSI TX IP。确认命令/视频模式、像素格式、blanking 包、LP/HS 传输和可选反向响应；DSI-2 新特性须确认版本。

## 位宽与参数

RGB888 每像素 24 位，本例每拍 2 像素即 48 位。若一长包承载一行 640 像素，像素载荷 WC=1920 字节；不计包头、CRC 和其它包。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_dsi_pixels / i_dsi_de | 入 48 位/入 1 位 | 本例像素域上升沿接收一组。 |
| o_dsi_cmd_valid / i_dsi_cmd_ready / o_dsi_cmd_byte | 出/入/出，1/1/8 位 | 示例核侧命令 FIFO 接口。 |
| i_dsi_panel_ready | 输入，1 位 | 本地面板初始化状态，不是 DSI 串行引脚。 |
| o_dsi_clk_p / o_dsi_clk_n / io_dsi_data_p / io_dsi_data_n | 出/出/双向/双向，1/1/C_LANES/C_LANES 位 | 本例为经典转发时钟 [D-PHY](d-phy.md) 主机。含 BTA 时按 PHY 配置交接可回传的 lane；纯发送板按实际引脚列输出。 |

</div>

## 功能实现

保持命令顺序及面板规定延时，再使能视频。线路按选定 PHY 对接，不将像素时钟直接当高速 lane 时钟。

## 输入组合与预期效果

- 面板仍在退出睡眠等待期时不发第一帧；已就绪后用不同的 RGB 分量检查 VC、WC 和分量映射。

参考：[MIPI DSI](https://www.mipi.org/specifications/dsi) · [MIPI DCS](https://www.mipi.org/specifications/display-command-set)。
