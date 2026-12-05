# ALTDDIO_OUT：按上升沿/下降沿送出一对数据

**适用目标**　altera / Cyclone V / ddio。单端/差分按 bank 在 Pin Planner 配置；源同步 DDR I/O 由该族 DDIO IP 生成。

用于 Quartus 支持 ALTDDIO_OUT 的旧系列。以 WIDTH=1 为例，高、低两个并行字送到同一根数据脚；向 Agilex 的 GPIO IP 移植时重新按生成的时序图映射端口。

## 用途

把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。适合源同步 DDR 发送端，需要在一根数据线上每周期传两位。

## 端口与参数

| formal | 方向/宽度 | 本例约定 |
|---|---|---|
| datain_h | 输入 WIDTH 位 | 用于 outclock 上升沿的数据 |
| datain_l | 输入 WIDTH 位 | 用于 outclock 下降沿的数据 |
| outclock、outclocken | 入，各 1 | 输出时钟及可选时钟使能 |
| oe | 可选输入 1 | 高有效输出使能；有 OE 寄存时需计入切换延迟 |
| dataout | 输出 WIDTH 位 | 每个时钟周期传两组数据 |

## 接线与时序

让两组输入在核要求的并行采样窗口内同时稳定。若要生成转发时钟，将 h 固定 1、l 固定 0；也可反过来以形成相反相位。若接收端再采样 DDR 数据，应据板级延迟决定转发相位。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ALTDDIO_OUT
// Module Name: altddio_out_example
// Description: Uses altddio_out for double-data-rate I/O.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ALTDDIO_OUT.md
// Dependencies: altddio_out
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ALTDDIO_OUT
// 模块名称: altddio_out_example
// 模块说明: 把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ALTDDIO_OUT.md
// 依赖文件: altddio_out
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module altddio_out_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // outclock：输出双沿时钟，决定两个发送位槽

	//---------------双沿数据接口---------------//
	input wire i_rise_bit,                      // datain_h：上升沿对应的并行输入
	input wire i_fall_bit,                      // datain_l：下降沿对应的并行输入
	output wire o_ddr_pad                       // dataout：送往管脚的双沿数据
);

	//--------------模块实例化区域--------------//
	// altddio_out：把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。
	altddio_out #(
		.width(1)                               // 参数，单通道双沿输出。
	)u_tx(
		.outclock(i_clk),                       // 1 位，输出双沿时钟，决定两个发送位槽。
		.outclocken(1'b1),                      // 1 位，时钟使能固定为高，连续更新数据。
		.datain_h(i_rise_bit),                  // 1 位，上升沿对应的并行输入。
		.datain_l(i_fall_bit),                  // 1 位，下降沿对应的并行输入。
		.dataout(o_ddr_pad)                     // 1 位，送往管脚的双沿数据。
	);
endmodule
```

## 输入与预期

![本例时序](altddio_out-timing.svg)

[WaveDrom 源文件](altddio_out-timing.json)

已退出复位并进入稳定输出，两个并行输入保持相反。观察连续四个输出边沿后的稳定值。

先持续给 h/l=1/0，再换 0/1。稳定后一个时钟周期的两个半周期应前高后低，再前低后高。关闭可选 oe 确认释放延迟，重新开放时检查首个完整字；先记录输出流水再判断位序。

[Altera ALTDDIO_OUT 信号和极性](https://docs.altera.com/r/docs/683148/current/altddio_out-ip-core-signals)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)
