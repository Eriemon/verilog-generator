# HDMI 接口设计

## 模块边界

以 FPGA 为发送端（Source）。确认是 FPGA 内的 PHY 直接驱动差分线，还是 FPGA 送并行像素给外置 HDMI 发射芯片。前者的 FPGA 顶层有 TMDS 差分输出；后者的差分线从外置芯片走到连接器，FPGA 顶层通常是并行像素输出及芯片配置接口。以原理图中实际驱动差分对的器件为准。下例选择前者和经典 TMDS 模式。

## 位宽与参数

RGB 模式像素宽 `3*C_BPC*C_PPC`；下例默认 RGB888×1 为 24 位，RGB888×2 为 48 位。YCbCr 4:2:2/4:2:0 的采样及打包另行定义。经典 TMDS 有三对数据及一对时钟；FRL 另按协商的 lane 数和速率配置。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_hdmi_clk / i_hdmi_vde | 输入，各 1 位 | 像素侧上升沿采样；VDE=1 读取像素组。 |
| i_hdmi_hsync / i_hdmi_vsync / i_hdmi_data | 入各 1 位/入 3×BPC×PPC 位 | 按当前视频模式解释同步极性和分量顺序。 |
| i_hdmi_hpd / o_hdmi_stream_enable | 输入/输出，各 1 位 | HPD 高提示连接；stream_enable 为本地条件满足后交付像素的使能。 |

</div>

## 板级发送端口（TMDS）

下面是连接内部像素源和外部显示器的包装模块声明。默认 RGB888、1 像素/拍，因此像素输入为 24 位；若选 2 PPC，则输入为 48 位。两种配置的 TMDS 输出均为三对数据和一对转发时钟。

```verilog
module hdmi_tmds_tx_top #(
	//----------------可覆盖参数----------------//
	parameter integer C_BPC = 8,                // 每个颜色分量的位宽
	parameter integer C_PPC = 1                 // 每时钟并行传输的像素数
)
(
	//---------------像素输入接口---------------//
	// 像素源 → HDMI TX，均在像素域采样
	input wire i_hdmi_clk,                      // 像素域采样时钟
	input wire i_hdmi_vsync,                    // 垂直同步
	input wire i_hdmi_hsync,                    // 水平同步
	input wire i_hdmi_vde,                      // 有效像素区指示
	input wire [3*C_BPC*C_PPC-1:0] i_hdmi_data, // 并行像素载荷

	//---------------板级控制接口---------------//
	// 板级控制；此例另有一颗由 FPGA 复位的外部器件
	output wire o_hdmi_rstn,                    // 外部器件低有效复位
	input wire i_hdmi_hpd,                      // 接收端热插拔检测

	//---------------HDMI DDC总线---------------//
	inout wire io_hdmi_ddc_scl,                 // DDC 配置总线时钟
	inout wire io_hdmi_ddc_sda,                 // DDC 双向数据

	//---------------TMDS差分输出---------------//
	// PHY → HDMI 连接器
	output wire o_hdmi_clk_p,                   // TMDS 转发时钟正端
	output wire o_hdmi_clk_n,                   // TMDS 转发时钟负端
	output wire [2:0] o_hdmi_tx_p,              // TMDS 串行数据正端
	output wire [2:0] o_hdmi_tx_n               // TMDS 串行数据负端
);
```

- `o_hdmi_clk_p/n` 是送到连接器的 TMDS 时钟对；`i_hdmi_clk` 是并行像素输入时钟。两者的频率关系由像素格式、PPC、链路模式及 PHY 决定。串行器和差分输出使用所选器件支持的 PHY/GT 或专用 I/O 原语，约束按实际差分管脚。
- `i_hdmi_hpd` 从显示器侧返回，按板级电平转换接入。连接器 DDC 是开漏双向总线，输出低或释放，并回读引脚，用于 EDID 及适用时的 SCDC。板上配置发射芯片寄存器的 I²C 若是另一个网络，应单独列出。
- `o_hdmi_rstn` 低有效，去向须写到具体器件的复位脚；板上没有此连接时省略。若实际是模块自身接收的复位，则应按其方向另定义输入。HDMI 连接器不定义这个复位输出。
- 若任务是从 HDMI **输入连接器**收视频，角色变成 Sink：在直接接收 TMDS 的拓扑中，数据对和时钟对是输入，HPD 由 Sink 向 Source 指示，解码后的并行像素才是交给处理模块的输出。先确认 TX/RX，不能仅据“输入通道”标题判定连接器方向。
- FRL 需另列 3 或 4 条数据 lane；四 lane 模式可复用原 TMDS 时钟对承载数据，不能把该对固定定义为转发时钟。[AMD HDMI PHY 第四通道说明](https://docs.amd.com/r/en-US/hdmi_gt_controller/Using-Fourth-GT-Channel-as-the-TX-TMDS-Clock-Source) · [外置发射芯片边界示例 ADV7511](https://www.analog.com/en/products/adv7511.html)

## 功能实现

读取显示端能力，在兼容的模式下配置时钟和 IP。TMDS 的有效视频、控制期和数据岛由发送子系统处理；选择 FRL 时另验证训练完成和失链恢复。本地清零使能不能停止自由运行的源，需定义消隐或丢帧。

## 输入组合与预期效果

- HPD 高但时钟尚未锁定：保持流禁用；模式就绪后从规定帧边界放行。
- 连续送红、蓝两个不同像素并转入消隐，检查分量和 lane 顺序、首末有效拍与选定模式一致。

参考：[AMD HDMI 原生视频接口](https://docs.amd.com/r/en-US/v_hdmi_rx_ss/Native-Video-Interface) · [HDMI Forum 规范概览](https://www.hdmi.org/spec/hdmi2)。
