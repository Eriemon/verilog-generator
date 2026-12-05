# SmartFusion2 / IGLOO2 BIBUF：双向数据脚的 E 与 Y

**适用目标**　microsemi / SmartFusion2 / io。该代宏有 `BIBUF`、`INBUF_DIFF`、`OUTBUF_DIFF`、`DDR_IN`；核对 pad 方向和 OE 极性。

BIBUF 用在实际双向 pad。以下以推挽控制为例：仅在本端获得总线所有权时允许驱动。在输入模式下用 Y 采样外部电平。

## 用途

让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。适合共享数据线，切换方向时须给双方留出释放时间。

## 端口与参数

| formal | 方向/位数 | E、D、PAD 的关系 |
|---|---|---|
| D | 入 1 | 待驱动数据 |
| E | 入 1 | 1 为输出，0 时输出级释放 |
| PAD | 双向 1 | 顶层双向管脚；输入模式由对端或上下拉决定电平 |
| Y | 出 1 | 输出模式回读 D；输入模式读 PAD，悬空时不保证确定值 |

## 接线与时序

向外传数据时先建立 D，再在已约定的换向周期置 E；交出总线时先撤销 E，再允许对端驱动。若用作开漏，D 固定 0，只有要拉低时才置 E。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: BIBUF
// Module Name: bibuf_example
// Description: Uses BIBUF for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: BIBUF.md
// Dependencies: BIBUF
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: BIBUF
// 模块名称: bibuf_example
// 模块说明: 让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: BIBUF.md
// 依赖文件: BIBUF
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module bibuf_example
(
	//---------------管脚缓冲接口---------------//
	input wire i_tx_data,                       // D：待驱动到管脚的一位数据
	input wire i_drive_enable,                  // E：高时驱动，低时释放管脚
	inout wire io_pin,                          // PAD：对外双向物理管脚
	output wire o_rx_data                       // Y：回读线上的电平，供接收逻辑采样
);

	//--------------模块实例化区域--------------//
	// Y 始终送回接收逻辑，便于检测实际线状态。
	BIBUF u_pad(
		.D(i_tx_data),                          // 1 位，待驱动到管脚的一位数据。
		.E(i_drive_enable),                     // 1 位，高时驱动，低时释放管脚。
		.PAD(io_pin),                           // 1 位，对外双向物理管脚。
		.Y(o_rx_data)                           // 1 位，回读线上的电平，供接收逻辑采样。
	);
endmodule
```

## 输入与预期

![本例时序](bibuf-timing.svg)

[WaveDrom 源文件](bibuf-timing.json)

外部未驱动且无上拉，关闭发送时焊盘高阻。

TB 先将对端置 Z，E=1 时依次送 0、1，PAD 和 Y 均应跟随。E=0 后让对端驱动 0，再驱动 1，Y 应跟随对端。最后双方都释放且无偏置时，不应对 Y 作 0/1 断言。

[Libero BIBUF 官方真值表](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/swdocs/libero/sf2_mlg_2025_2.pdf#page=33)

### 本系列依据

- [SmartFusion2 / IGLOO2 Macro Library](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/ProductDocuments/UserGuides/sf2_mlg.pdf)
- [SmartFusion2 / IGLOO2 高速 DDR 接口](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/ProductDocuments/SoC/SmartFusion2_IGLOO2_DDR_UG0446_V8.pdf)
