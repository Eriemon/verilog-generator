# OSER8：按并行字发送 8 个串行位

**适用目标**　gowin / GW1NSR / serdes。普通 IOLOGIC 有串并能力，如 GW1N 部分器件的 I/O 位置受限；与带 CDR 的高速串行通道分开。

Gowin SystemIO 的 8:1 输出路径。每个 PCLK 周期接受一个并行字，双沿传输要求 FCLK 为 PCLK 的 4 倍，并按器件规定使用分频/高速时钟网络。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 端口与参数

| formal | 方向/位数 | 使用方法 |
|---|---|---|
| D0…D7 | 入，各 1 位 | 一个并行字的八个输入，显式绑定各位 |
| PCLK、FCLK | 入，各 1 位 | 并行与高速时钟，须满足生成例的相位关系 |
| RESET | 入 1 | 异步复位；在时钟已稳定后按要求释放 |
| TX0…TX3 | 入，各 1 位 | 三态控制序列；只用数据输出时按配置固定 |
| Q0、Q1 | 出，各 1 位 | Q0 接输出 buffer 的 I；Q1 可接 OEN 或在单向口留空 |

## 接线与时序

按下列接法把 byte 的 bit0 映给 D0，接收端用训练字标记字起点并按所选器件时序图核对第一位。不要用另一个 always 块在普通逻辑中把两个不相关时钟拼接成 FCLK。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: OSER8
// Module Name: oser8_example
// Description: Uses OSER8 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: OSER8.md
// Dependencies: OSER8
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: OSER8
// 模块名称: oser8_example
// 模块说明: 在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: OSER8.md
// 依赖文件: OSER8
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oser8_example
(
	//-----------------串并转换-----------------//
	input wire [7:0] i_data,                    // 串并转换载荷

	//----------------时钟与复位----------------//
	input wire i_word_clk,                      // PCLK：并行字时钟，装入一组 8 位
	input wire i_fast_clk,                      // FCLK：高速双沿发送时钟，本例为字钟的 4 倍
	input wire i_reset,                         // RESET：异步复位，等待时钟稳定后释放

	//-----------------串并转换-----------------//
	output wire o_serial_data                   // Q0：串行数据输出，接管脚输出缓冲
);

	//--------------模块实例化区域--------------//
	// Q0 是串行数据，Q1 是输出三态控制。
	OSER8 u_serialize(
		.D0(i_data[0]),                         // 1 位，并行字第 0 位，映射到第 0 号串行位槽。
		.D1(i_data[1]),                         // 1 位，并行字第 1 位，映射到第 1 号串行位槽。
		.D2(i_data[2]),                         // 1 位，并行字第 2 位，映射到第 2 号串行位槽。
		.D3(i_data[3]),                         // 1 位，并行字第 3 位，映射到第 3 号串行位槽。
		.D4(i_data[4]),                         // 1 位，并行字第 4 位，映射到第 4 号串行位槽。
		.D5(i_data[5]),                         // 1 位，并行字第 5 位，映射到第 5 号串行位槽。
		.D6(i_data[6]),                         // 1 位，并行字第 6 位，映射到第 6 号串行位槽。
		.D7(i_data[7]),                         // 1 位，并行字第 7 位，映射到第 7 号串行位槽。
		.TX0(1'b0),                             // 1 位，三态序列第 0 位固定低，本例只使用 Q0 单向数据。
		.TX1(1'b0),                             // 1 位，三态序列第 1 位固定低，本例只使用 Q0 单向数据。
		.TX2(1'b0),                             // 1 位，三态序列第 2 位固定低，本例只使用 Q0 单向数据。
		.TX3(1'b0),                             // 1 位，三态序列第 3 位固定低，本例只使用 Q0 单向数据。
		.PCLK(i_word_clk),                      // 1 位，并行字时钟，装入一组 8 位。
		.FCLK(i_fast_clk),                      // 1 位，高速双沿发送时钟，本例为字钟的 4 倍。
		.RESET(i_reset),                        // 1 位，异步复位，等待时钟稳定后释放。
		.Q0(o_serial_data),                     // 1 位，串行数据输出，接管脚输出缓冲。
		.Q1()                                   // 1 位，未使用输出三态通路，三态控制输出留空。
	);
endmodule
```

## 输入与预期

![本例时序](oser8-timing.svg)

[WaveDrom 源文件](oser8-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

以 D0 先出的外部合同为例，8'h53 的连续八个采样值应为 1,1,0,0,1,0,1,0；下一字换成 8'hA6 以检查字边界。用厂家行为模型或实测先确定从锁存到首位的流水延迟；黑盒模型只能检查接线。

[Gowin SystemIO OSER8 引脚与时序](https://www.gowinsemi.com/upload/database_doc/10/document/5b5af19f42f42.pdf#page=31)

### 本系列依据

- [Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf)
- [GW1N 系列数据手册](https://www.gowinsemi.com/upload/database_doc/1752/document/695567e1b53d5.pdf)
- [GitHub · Yosys Gowin 声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
