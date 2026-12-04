# USRMCLK

**适用目标**　lattice/ecp5um5g / configuration。

配置结束后由用户逻辑驱动专用 Master SPI 时钟管脚。芯片的 MCLK 是隐式连接，RTL 中仅连接这两个 fabric 侧输入。

## 用途

在 ECP5 完成配置后，从用户逻辑驱动或释放专用 MCLK 管脚。适合应用需要重新访问配置用 SPI Flash，并由 FPGA 接管 Flash 时钟的设计。

## 完整示例

```verilog
module usrmclk_example(
    input wire i_spi_clk,
    input wire i_release
);

    USRMCLK u_core(
        .USRMCLKI(i_spi_clk),               // 1 位，应用侧送往专用 MCLK 管脚的电平。
        .USRMCLKTS(i_release)               // 1 位，高时释放 MCLK 输出。
    );
endmodule
```

## 输入与预期

先释放管脚。确认配置流程交还总线后，使能输出并发送完整时钟周期，再在总线空闲时释放。示意图假设外部无其他驱动。

![本例时序](usrmclk-timing.svg) · [WaveDrom 源文件](usrmclk-timing.json)

[Lattice ECP5/ECP5-5G sysCONFIG User Guide，USRMCLK](https://www.latticesemi.com/api/document/download?id=50462#page=28)
