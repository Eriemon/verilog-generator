# 原生视频处理接口 Video

## 模块边界

项目内以并行像素流连接图像处理级。输入输出共用 `i_video_clk`。每个上升沿前稳定的行同步、场同步、数据使能和像素作为一个整体采样。本例 HSYNC/VSYNC 高脉冲有效、VDE 高表示有效像素，消隐期间输出数据清零。同步极性、分辨率、扫描方式、颜色格式、每拍像素数和延迟由当前模块 spec 与上下游确认。

## 位宽与参数

RGB 每像素三分量，本例 `C_BITS_PER_COMPONENT=8`（支持 8/10/12），`C_PIXELS_PER_CLK=1`（支持 1/2/4）。输入和输出数据均为 `3*C_BITS_PER_COMPONENT*C_PIXELS_PER_CLK` 位；RGB888×1 为 24，RGB101010×2 为 60。lane 0 在低位，表示先显示的像素；每个 lane 自高至低为 R、G、B。时钟、行同步、场同步及 VDE 各 1 位。每行有效像素数须能被 PPC 整除；如需残拍，单独约定逐 lane 有效掩码。

## 端口与采样

<div align="center">

| 端口 | 方向与位宽 | 功能与有效条件 |
|:---:|:---:|:---:|
| i_video_clk | 输入，1 位 | 像素组采样时钟，上升沿工作。 |
| i_video_hsync / i_video_vsync | 输入，各 1 位 | 行/场同步脉冲，消隐期也采样。本例高有效。 |
| i_video_vde | 输入，1 位 | 1 表示本拍全部 lane 是有效像素；0 表示消隐。 |
| i_video_data | 输入，3×BPC×PPC 位 | 当前像素组，VDE 有效时读取。 |
| o_video_hsync / o_video_vsync | 输出，各 1 位 | 与所对应的输出像素组同级延迟；消隐期间仍传递同步。 |
| o_video_vde | 输出，1 位 | 当前输出像素组有效标记。 |
| o_video_data | 输出，3×BPC×PPC 位 | 本例有效时原样传递，消隐时为 0。 |

</div>

## 功能实现

下面的一级流水示例给出完整模块接口。没有反压或输出时钟端口。若算法延迟为 L 级，则控制信息与数据一起通过相同的 L 级。含行缓存、裁剪、缩放或变帧率时须另定坐标映射和输出时序。跨时钟域时明确定义异步缓冲、满空策略和读端时序生成。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: video
// Module Name: video_pixel_register
// Description: Demonstrates video interface timing.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: video.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: video
// 模块名称: video_pixel_register
// 模块说明: 将像素载荷和同步标志对齐寄存，在消隐期间清零输出载荷。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: video.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module video_pixel_register #(
	//----------------可覆盖参数----------------//
	parameter integer C_BITS_PER_COMPONENT = 8, // 每个像素分量的位宽
	parameter integer C_PIXELS_PER_CLK = 1      // 每个时钟周期传输的并行像素数
)
(
	//----------------时钟与复位----------------//
	input wire i_video_clk,                     // 像素域采样时钟

	//---------------视频数据接口---------------//
	input wire i_video_hsync,                   // 水平同步
	input wire i_video_vsync,                   // 垂直同步
	input wire i_video_vde,                     // 有效像素区指示
	input wire [3*C_BITS_PER_COMPONENT*C_PIXELS_PER_CLK-1:0] i_video_data, // 并行像素载荷
	output reg o_video_hsync,                   // 水平同步
	output reg o_video_vsync,                   // 垂直同步
	output reg o_video_vde,                     // 有效像素区指示
	output reg [3*C_BITS_PER_COMPONENT*C_PIXELS_PER_CLK-1:0] o_video_data // 并行像素载荷
);

	//-------------主要任务处理区域-------------//
	// 在像素时钟沿登记同步标志，消隐时将输出载荷清零。
	always@(posedge i_video_clk)begin
		o_video_hsync <= i_video_hsync;
		o_video_vsync <= i_video_vsync;
		o_video_vde   <= i_video_vde;
		o_video_data  <= i_video_vde ? i_video_data : {3*C_BITS_PER_COMPONENT*C_PIXELS_PER_CLK{1'b0}};
	end
endmodule
```

## 输入组合与预期效果

在沿前驱动，沿后读本级输出；下游寄存器在下一沿采到这一组。首个采样沿之前输出未定义。下表取 RGB888×1。

<div align="center">

| 沿 | 输入 HS / VS / VDE / DATA | 沿后输出 HS / VS / VDE / DATA | 检查点 |
|:---:|:---:|:---:|:---:|
| 0 | 0 / 0 / 1 / 0x123456 | 0 / 0 / 1 / 0x123456 | 有效像素采入 |
| 1 | 1 / 0 / 0 / 0xABCDEF | 1 / 0 / 0 / 0 | 水平消隐；行同步仍传播 |
| 2 | 0 / 1 / 0 / 0xFFFFFF | 0 / 1 / 0 / 0 | 场同步与消隐对齐 |
| 3 | 0 / 0 / 1 / 0x00FF80 | 0 / 0 / 1 / 0x00FF80 | 恢复有效像素 |

</div>

附加验收用 RGB101010×2：令 lane 0 和 lane 1 的分量均不同，检查 60 位均保留且像素顺序未反转。原生视频转 AXI4-Stream 时单独确认 SOF/EOL、有效区剥离与下游反压；不能直接把 HSYNC 连到 TLAST。

图中每格是两个上升沿之间的稳定值。第 k 格输入在该格结束的上升沿采入，第 k+1 格显示寄存输出；消隐数据被清零，同步仍延迟一级。数据标签为十六进制。

<div align="center">

![同步、有效和像素对齐的一级延迟](video-pipeline.svg)

</div>

[WaveDrom 源](video-pipeline.json)

本页端口为项目约定。原生视频时序可对照 [AMD Video Output Interface](https://docs.amd.com/r/en-US/pg044_v_axis_vid_out/Video-Output-Interface)。
