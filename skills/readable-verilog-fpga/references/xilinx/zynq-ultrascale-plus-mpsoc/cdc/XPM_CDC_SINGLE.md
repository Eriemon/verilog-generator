# XPM_CDC_SINGLE：单比特电平跨域

**适用目标**　xilinx / Zynq UltraScale+ MPSoC / cdc。宏 `XPM_CDC_SINGLE` 用于稳定的单比特电平；事件用脉冲/握手宏，数据流用异步 FIFO。验证目的域采样与复位释放。

示例将持续有效的状态位送入异步目的域。目的域两级寄存；源数据本来就是寄存器输出，省去宏内的源寄存。无复位端口，使用端先等待同步链填充。

## 用途

把一个持续足够久的单比特电平同步到目的时钟域。适合模式使能、链路就绪等状态，接收端允许观察到变化的时刻相差一个目的时钟周期。

## 端口与参数

| formal 或参数 | 位数/设置 | 本例语义 |
|---|---|---|
| src_in | 入 1 | 源域寄存器的稳定电平 |
| src_clk | 入 1 | SRC_INPUT_REG=0 时不用于采样 |
| dest_clk | 入 1 | 目的域采样时钟 |
| dest_out | 出 1 | 同步链末级，只在目的域使用 |
| DEST_SYNC_FF | 2 | 级数影响 MTBF 和延迟；按可靠性目标调整 |
| SIM_ASSERT_CHK | 1 | 打开宏的仿真使用检查 |

## 接线与时序

若 src_in 在 D0 之前已稳定，则 D0 后第一级取新值，D1 后末级才可见。接近 D0 的异步翻转可能晚一拍出现。目的域遇到停钟时没有有界延迟。每位单独同步不能保证总线取自同一个字。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: XPM_CDC_SINGLE
// Module Name: xpm_cdc_single_example
// Description: Uses xpm_cdc_single for clock-domain crossing.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: XPM_CDC_SINGLE.md
// Dependencies: xpm_cdc_single
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: XPM_CDC_SINGLE
// 模块名称: xpm_cdc_single_example
// 模块说明: 把一个持续足够久的单比特电平同步到目的时钟域。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: XPM_CDC_SINGLE.md
// 依赖文件: xpm_cdc_single
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module xpm_cdc_single_example
(
	//-----------------跨域传输-----------------//
	input wire i_status,                        // src_in：待跨域的单比特稳定电平

	//-----------------源时钟域-----------------//
	input wire i_src_clk,                       // src_clk：源域时钟；关闭源寄存器后不用于源端采样

	//----------------目的时钟域----------------//
	input wire i_dst_clk,                       // dest_clk：两级同步器都在目的域时钟采样

	//-----------------跨域传输-----------------//
	output wire o_status                        // dest_out：目的域末级输出，只从这里扇出
);

	//--------------模块实例化区域--------------//
	// 稳定电平从源寄存器跨到目的时钟。
	xpm_cdc_single #(
		.DEST_SYNC_FF(2),                       // 参数，目的时钟域同步链为两级。
		.SRC_INPUT_REG(0),                      // 参数，源信号已由寄存器产生，宏内不再加一级。
		.SIM_ASSERT_CHK(1)                      // 参数，启用宏的使用检查，诊断输入变化等条件。
	)u_status_sync(
		.src_in(i_status),                      // 1 位，待跨域的单比特稳定电平。
		.src_clk(i_src_clk),                    // 1 位，源域时钟；关闭源寄存器后不用于源端采样。
		.dest_clk(i_dst_clk),                   // 1 位，两级同步器都在目的域时钟采样。
		.dest_out(o_status)                     // 1 位，目的域末级输出，只从这里扇出。
	);
endmodule
```

## 输入与预期

![本例时序](xpm_cdc_single-timing.svg)

[WaveDrom 源文件](xpm_cdc_single-timing.json)

初态已稳定为低；源在第②个目的沿之前拉高并保持。理想采样下，两级同步在第③沿后输出高。

取目的周期 10 ns，避开边沿让 src_in 从 0 变 1 并长期保持，检查第二个完整采样沿后 dest_out=1。再产生完整落在两个目的沿之间的短脉冲，允许完全看不到；需要每次事件都交付时改用握手/异步 FIFO。仿真检查时序关系，CDC/布局报告核对同步器识别。

[AMD · XPM_CDC_SINGLE](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_CDC_SINGLE)

### 本系列依据

- [UG974 器件库](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries)
- [AMD UNISIM RAMB36E2 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/RAMB36E2.v)
