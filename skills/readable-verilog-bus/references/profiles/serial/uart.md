# UART 接口设计

## 模块边界

示例模块 `uart_transceiver` 提供独立 TX/RX 字节通道和两根逻辑侧串行线。先确定 `C_CLK_HZ`、`C_BAUD`、数据位数、校验类型与停止位数。以下取 8N1、LSB 先行、同步高有效复位、沿后观察；ready/valid 是本例系统侧接口。

## 位宽与参数

`C_DATA_BITS` 表示每帧的有效数据位数；本设计支持 5、6、7、8，默认 8。并行 TX/RX 载荷均声明为 `[C_DATA_BITS-1:0]`；例如配置为 7 时两端为 `[6:0]`，8N1 图使用默认值。线侧 TX/RX、时钟、复位、握手及错误标记始终为 1 位。无校验且一个停止位时帧长为 `1+C_DATA_BITS+1` 个位槽；帧长不等于串行引脚宽度。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_uart_clk / i_uart_reset | 输入，各 1 位 | 系统上升沿采样；i_uart_reset=1 清有效位并令 TX 回到空闲高。 |
| i_uart_tx_valid / o_uart_tx_ready | 输入/输出，各 1 位 | 上升沿两者均为 1 时接受一次字节；等待期间源保持 i_uart_tx_valid 和 i_uart_tx_data。 |
| i_uart_tx_data | 输入，`C_DATA_BITS` 位（默认 8） | 仅在 TX 握手沿锁存；之后输入变化不改变在途帧。 |
| o_uart_tx_serial | 输出，1 位 | 空闲/停止=1，起始=0；各数据位维持一个位周期。 |
| i_uart_rx_serial | 输入，1 位 | 异步逻辑电平，空闲=1；经同步链检测起始下降沿并在位中心判决。 |
| o_uart_rx_data / o_uart_rx_valid / i_uart_rx_ready | 出/出/入，`C_DATA_BITS` / 1 / 1 位 | 收到完整帧后交付；valid 与 ready 同高的系统沿消费，否则保持载荷与状态。 |
| o_uart_rx_frame_error / o_uart_rx_overrun | 输出，各 1 位 | 本例前者随字节标记停止位采低；后者在已占满且下一帧完成时给一拍高脉冲。 |

</div>

## 功能实现

本例模块声明如下，实例可命名为 `u_console_uart`，表示它在父模块中承载控制台字节流：

```verilog
module uart_transceiver #(
	//----------------可覆盖参数----------------//
	parameter integer C_CLK_HZ = 50_000_000,    // 驱动 UART 的系统时钟频率，单位 Hz
	parameter integer C_BAUD   = 115_200,       // 串行发送和接收的目标波特率
	parameter integer C_DATA_BITS = 8           // 每个串行数据帧的有效数据位数
)
(
	//----------------时钟与复位----------------//
	input wire i_uart_clk,                      // UART 系统时钟
	input wire i_uart_reset,                    // 同步复位收发通路

	//---------------UART 发送接口--------------//
	input wire i_uart_tx_valid,                 // 上游持有待发字节
	output wire o_uart_tx_ready,                // 发送器可接受一个字节
	input wire [C_DATA_BITS-1:0] i_uart_tx_data, // 上游提交的发送字节
	output wire o_uart_tx_serial,               // 串行发送引脚

	//---------------UART 接收接口--------------//
	input wire i_uart_rx_serial,                // 串行接收引脚
	output wire [C_DATA_BITS-1:0] o_uart_rx_data, // 接收槽中保存的字节
	output wire o_uart_rx_valid,                // 接收槽中有有效字节
	input wire i_uart_rx_ready,                 // 下游可取走当前字节
	output wire o_uart_rx_frame_error,          // 当前接收字节的帧错误标志
	output wire o_uart_rx_overrun               // 新字节到达时接收槽仍被占用
);
```

配置 50 MHz/115200 时理想位周期约为 434.03 个系统时钟。若取整为 434，须按实际误差验证接收裕量。不要把一个位槽画成一个系统时钟。同步高复位使 TX 线回到 1、清 RX 有效和错误事件；无有效字节时不规定 o_uart_rx_data。

本例 TX 只在空闲且复位无效时给 o_uart_tx_ready=1；若规格需要停止位末拍直接换入下一字节，须另写接受条件及连续帧用例。RX 输出槽有字节时，o_uart_rx_valid=1；i_uart_rx_ready=0 期间 o_uart_rx_data 和 o_uart_rx_frame_error 保持。o_uart_rx_overrun 为独立事件脉冲，不覆盖槽中尚未消费的字节。

TX 按握手锁存字节，依次发送起始、数据、可选校验、停止。用位使能计数，验证整数分频误差或相位累加器误差及双停止位最大计数。RX 先确认起始位中心仍低，再采各数据位。线侧无法反压；本例持续解帧，单字节缓冲满时保留旧字节并丢弃新完成的整帧。同拍消费与新帧完成时允许换入。不要在被丢帧的数据位中途重新寻找起始沿。

## 输入组合与预期效果

- 正常发送：接受 0x53 后，按位槽观察“空闲 | 起始 | d0…d7 | 停止”应为 `1 | 0 | 1 1 0 0 1 0 1 0 | 1`；8N1 共 10 个帧内位槽。
- 输入竞争：发送忙且 o_uart_tx_ready=0 时呈现第二字节；仅在稍后握手沿装入。台架按每个实际位宽解码串行输出。
- 错误与恢复：停止位中心输入 0，o_uart_rx_frame_error 与当前字节同时有效。第一字节被反压期间再来一帧，分别在帧中途解除和持续到帧尾，检查无伪字节、按约定换入或拉高 o_uart_rx_overrun。

参考：[UART 帧定义](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/ReferenceManuals/60001107H.pdf)及[串行接口族资料](../serial.md)。

下图横轴每格为一个 TX 位槽。系统侧即使 i_uart_tx_valid 连续为高，是否收了新字节仍取决于各系统上升沿上的 o_uart_tx_ready。例如三个沿的 o_uart_tx_ready 为 0、0、1 且 i_uart_tx_valid 始终为 1 时，0x53 仅在第三个沿被接受一次。

<div align="center">

![UART 8N1 发送 0x53 的位槽波形](uart-8n1.svg)

</div>

[WaveDrom 源文件](uart-8n1.json)
