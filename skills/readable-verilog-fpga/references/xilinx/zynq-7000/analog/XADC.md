# XADC

**适用目标**　xilinx/zynq-7000 / analog。

读取默认监测序列中的片上温度。用户按 DCLK 提供读请求，并等待 DRDY 后才发下一笔；本接口输出原始 12 位 ADC 码。

## 用途

让业务逻辑读取 7 Series 的片上模拟监测结果。适合温度遥测或过温判断，本例通过 DRP 取得内部温度传感器的原始转换码。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: XADC
// Module Name: xadc_example
// Description: Uses XADC for analog conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: XADC.md
// Dependencies: XADC
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: XADC
// 模块名称: xadc_example
// 模块说明: 让业务逻辑读取 7 Series 的片上模拟监测结果。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: XADC.md
// 依赖文件: XADC
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module xadc_example
(
	//----------------时钟与复位----------------//
	input wire i_dclk,                          // DCLK：DRP 时钟，本例取 50 MHz
	input wire i_reset,                         // RESET：高有效复位

	//--------------转换结果与控制--------------//
	input wire i_read,                          // DEN：发起一个 DCLK 周期的读请求
	output wire o_valid,                        // DRDY：本次 DRP 读完成
	output wire [11:0] o_temp_code              // 从状态读数提取的温度码
);

	//-----------------其他信号-----------------//
	// 保存 DRP 的完整读回字，供温度码取位。
	wire [15:0] status_word;                    // 按寄存器地址返回的完整状态字

	//---------------输出信号连线---------------//
	// 取 DRP 状态字的高 12 位作为温度码。
	assign o_temp_code = status_word[15:4];

	//--------------模块实例化区域--------------//
	// XADC：让业务逻辑读取 7 Series 的片上模拟监测结果。
	XADC #(
		.INIT_42(16'h0800)                      // 参数，DCLK 除以 8 得 ADC 转换时钟。
	)u_core(
		.DCLK(i_dclk),                          // 1 位，DRP 时钟，本例取 50 MHz。
		.RESET(i_reset),                        // 1 位，高有效复位。
		.DEN(i_read),                           // 1 位，发起一个 DCLK 周期的读请求。
		.DADDR(7'h00),                          // 7 位，温度状态寄存器地址。
		.DWE(1'b0),                             // 1 位，固定为只读访问。
		.DI(16'b0),                             // 16 位，未使用的写数据。
		.DRDY(o_valid),                         // 1 位，本次 DRP 读完成。
		.DO(status_word),                       // 16 位，温度码位于高 12 位。
		.CONVST(1'b0),                          // 1 位，使用内部传感器与连续转换，未使用此外部输入。
		.CONVSTCLK(1'b0),                       // 1 位，使用内部传感器与连续转换，未使用此外部输入。
		.VN(1'b0),                              // 1 位，使用内部传感器与连续转换，未使用此外部输入。
		.VP(1'b0),                              // 1 位，使用内部传感器与连续转换，未使用此外部输入。
		.VAUXP(16'b0),                          // 16 位，使用内部传感器与连续转换，未使用此外部输入。
		.VAUXN(16'b0),                          // 16 位，使用内部传感器与连续转换，未使用此外部输入。
		.BUSY(),                                // 1 位，转换忙，本例不使用。
		.CHANNEL(),                             // 5 位，正在转换的通道，本例不使用。
		.EOC(),                                 // 1 位，转换结束，本例不使用。
		.EOS(),                                 // 1 位，序列结束，本例不使用。
		.OT(),                                  // 1 位，过温报警，本例不使用。
		.ALM(),                                 // 8 位，报警组，本例不使用。
		.JTAGBUSY(),                            // 1 位，JTAG 访问忙，本例不使用。
		.JTAGLOCKED(),                          // 1 位，JTAG 锁定，本例不使用。
		.JTAGMODIFIED(),                        // 1 位，JTAG 修改状态，本例不使用。
		.MUXADDR()                              // 5 位，外部模拟复用选择，本例不使用。
	);
endmodule
```

## 输入与预期

等待内部温度转换完成后发一次 DEN，DRDY 有效时采样 DO[15:4]。图中的 980 为示意十六进制码，等待段省略，不代表固定温度或固定转换延迟。

![本例时序](xadc-timing.svg) · [WaveDrom 源文件](xadc-timing.json)

[AMD UG480，温度寄存器](https://docs.amd.com/r/en-US/ug480_7Series_XADC/Analog-Inputs) · [AMD UG953 · XADC](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/XADC)
