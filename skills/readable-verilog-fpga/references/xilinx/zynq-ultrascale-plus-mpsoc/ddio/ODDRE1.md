# ODDRE1 的同沿装载与双沿发送

**适用目标**　xilinx / Zynq UltraScale+ MPSoC / ddio。`IDDRE1`/`ODDRE1`，精确延迟用本系列 I/O delay 或 SelectIO Wizard 并验证校准。

ODDRE1 在上升沿采入 D1、D2，在相邻的两个半周期输出这一对位。下表为本例接线。

## 用途

把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。适合源同步 DDR 发送端，需要在一根数据线上每周期传两位。

## 端口与参数

| formal | 位宽或配置 | 本例行为 |
|---|---|---|
| C | 入 1 | 装载并行字，并作为双沿发送时钟 |
| D1、D2 | 入，各 1 位 | 同一上升沿采入，依次在两个半周期发送 |
| SR、SRVAL | 入 1、参数 1 位 | 复位后输出取 SRVAL |
| Q | 出 1 | 接输出缓冲或允许的 I/O 延迟路径 |

## 接线与时序

在上升沿前同时建立两位，以第一组 (1,0)、第二组 (0,1) 验证位序。若前级需要暂停，先在并行字边界实现保持，再送入 ODDRE1。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ODDRE1
// Module Name: oddre1_example
// Description: Uses ODDRE1 for double-data-rate I/O.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ODDRE1.md
// Dependencies: ODDRE1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ODDRE1
// 模块名称: oddre1_example
// 模块说明: 把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ODDRE1.md
// 依赖文件: ODDRE1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oddre1_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // C：源时钟，两个数据位从同一上升沿装入

	//---------------双沿数据接口---------------//
	input wire i_rise,                          // D1：在该周期第一半周期发送的位
	input wire i_fall,                          // D2：在该周期第二半周期发送的位

	//----------------时钟与复位----------------//
	input wire i_reset,                         // SR：高有效复位，连接本配置的复位源

	//---------------双沿数据接口---------------//
	output wire o_pad_data                      // Q：双沿输出 1 位，接 I/O 缓冲
);

	//--------------模块实例化区域--------------//
	// UltraScale/UltraScale+ 在 C 上升沿装入这一对并行位。
	ODDRE1 #(
		.SRVAL(1'b0)                            // 参数，SR 生效时将输出清零。
	)u_lane(
		.C(i_clk),                              // 1 位，源时钟，两个数据位从同一上升沿装入。
		.D1(i_rise),                            // 1 位，在该周期第一半周期发送的位。
		.D2(i_fall),                            // 1 位，在该周期第二半周期发送的位。
		.SR(i_reset),                           // 1 位，高有效复位，连接本配置的复位源。
		.Q(o_pad_data)                          // 1 位，双沿输出 1 位，接 I/O 缓冲。
	);
endmodule
```

## 输入与预期

![本例时序](oddre1-timing.svg)

[WaveDrom 源文件](oddre1-timing.json)

已退出复位并进入稳定输出，两个并行输入保持相反。观察连续四个输出边沿后的稳定值。

仿真等待全局启动复位释放并避开复位恢复期，观察稳定输出字。先保持 D1/D2=1/0 再改为 0/1，两个阶段的高低半周期应分别为 1/0 和 0/1；按库模型核对首次有效位的流水位置。

[UG953 · ODDR](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/ODDR) · [UG974 · ODDRE1](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/ODDRE1)

### 本系列依据

- [UG974 器件库](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries)
- [AMD UNISIM RAMB36E2 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/RAMB36E2.v)
