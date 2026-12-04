# IDES8 · 与 OSER8 配对的 1:8 接收

**适用目标**　gowin / GW2ANR。适用于所选引脚提供 IOLOGIC 8 位解串的配置。把输入缓冲接 D；单元使用独立的 Q0…Q7 命名输出。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

FCLK 双沿采样，PCLK 为并行字时钟；8:1 时两者频率比为 4:1。

```verilog
module ides8_example(
    input wire serial_in,
    input wire fast_clk,
    input wire word_clk,
    input wire align_step,
    input wire reset,
    output wire [7:0] rx_raw
);

    // FCLK 双沿采样，PCLK 为并行字时钟；8:1 时两者频率比为 4:1。
    IDES8 u_core(
        .D(serial_in),       // 1 位，连接输入缓冲输出的单比特数据。
        .FCLK(fast_clk),     // 1 位，使用该脚可达的高速采样钟。
        .PCLK(word_clk),     // 1 位，低速字时钟，业务在此域检查整字。
        .CALIB(align_step),  // 1 位，字边界校准请求，稳定锁定后撤销。
        .RESET(reset),       // 1 位，高有效复位；在两个时钟有效时按要求释放。
        .Q0(rx_raw[0]),      // 1 位，物理并行输出 Q0；训练后映射到协议位。
        .Q1(rx_raw[1]),      // 1 位，物理并行输出 Q1；训练后映射到协议位。
        .Q2(rx_raw[2]),      // 1 位，物理并行输出 Q2；训练后映射到协议位。
        .Q3(rx_raw[3]),      // 1 位，物理并行输出 Q3；训练后映射到协议位。
        .Q4(rx_raw[4]),      // 1 位，物理并行输出 Q4；训练后映射到协议位。
        .Q5(rx_raw[5]),      // 1 位，物理并行输出 Q5；训练后映射到协议位。
        .Q6(rx_raw[6]),      // 1 位，物理并行输出 Q6；训练后映射到协议位。
        .Q7(rx_raw[7])       // 1 位，物理并行输出 Q7；训练后映射到协议位。
    );
endmodule
```

## 采样与边界

输出 Q 编号首先作为物理位编号。用 walking-one 和不对称帧头测定时序图中的位槽，再在协议包装层处理顺序；普通字钟同步器不能代替 IOLOGIC 接收。

## 输入与预期

![本例时序](ides8-timing.svg)

[WaveDrom 源文件](ides8-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先输入 8 个 0、8 个 1，检查稳定整字，再将 OSER8 发出的 53、A6 接收并按协议顺序恢复。复位或校准后到再次锁字前不给业务 valid。

[Gowin SystemIO · IDES8](https://www.gowinsemi.com/upload/database_doc/10/document/5b5af19f42f42.pdf#page=31) · [GitHub 端口声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
