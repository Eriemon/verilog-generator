# USR_ACCESSE2

**适用目标**　xilinx/zynq-7000 / configuration。

访问当前比特流中的 USR_ACCESS 字段，可作为构建标识。Vivado 用 BITSTREAM.CONFIG.USR_ACCESS 设置该字。与芯片出厂唯一 ID 分开使用。

## 用途

在用户逻辑中读取随比特流写入的 32 位构建标识。适合让主机查询当前加载的硬件版本，或在现场日志中区分不同构建。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: USR_ACCESSE2
// Module Name: usr_accesse2_example
// Description: Uses USR_ACCESSE2 for device configuration access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: USR_ACCESSE2.md
// Dependencies: USR_ACCESSE2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: USR_ACCESSE2
// 模块名称: usr_accesse2_example
// 模块说明: 在用户逻辑中读取随比特流写入的 32 位构建标识。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: USR_ACCESSE2.md
// 依赖文件: USR_ACCESSE2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module usr_accesse2_example
(
	//-----------------配置访问-----------------//
	output wire [31:0] o_word,                  // DATA：来自当前比特流 USR_ACCESS 字段的值

	//----------------时钟与复位----------------//
	output wire o_cfg_clk,                      // CFGCLK：配置逻辑时钟

	//-----------------配置访问-----------------//
	output wire o_valid                         // DATAVALID：USR_ACCESS 寄存器更新指示
);

	//--------------模块实例化区域--------------//
	// USR_ACCESSE2：在用户逻辑中读取随比特流写入的 32 位构建标识。
	USR_ACCESSE2 u_core(
		.CFGCLK(o_cfg_clk),                     // 1 位，配置逻辑时钟。
		.DATA(o_word),                          // 32 位，来自当前比特流 USR_ACCESS 字段的值。
		.DATAVALID(o_valid)                     // 1 位，USR_ACCESS 寄存器更新指示。
	);
endmodule
```

## 输入与预期

例如生成配置字 1234ABCD。配置更新后核对 DATA 的稳定值；图中示意写入事件，不假定业务复位后再出现 DATAVALID。

![本例时序](usr_accesse2-timing.svg) · [WaveDrom 源文件](usr_accesse2-timing.json)

[AMD UG953 · USR_ACCESSE2](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/USR_ACCESSE2)
