# XADC

**适用目标**　xilinx/spartan-7 / analog。

读取默认监测序列中的片上温度。用户按 DCLK 提供读请求，并等待 DRDY 后才发下一笔；本接口输出原始 12 位 ADC 码。

## 用途

让业务逻辑读取 7 Series 的片上模拟监测结果。适合温度遥测或过温判断，本例通过 DRP 取得内部温度传感器的原始转换码。

## 完整示例

```verilog
module xadc_example(
    input wire i_dclk,
    input wire i_reset,
    input wire i_read,
    output wire o_valid,
    output wire [11:0] o_temp_code
);

    wire [15:0] status_word;
    assign o_temp_code = status_word[15:4];

    XADC #(
        .INIT_42(16'h0800)                  // 参数，DCLK 除以 8 得 ADC 转换时钟。
    )u_core(
        .DCLK(i_dclk),                      // 1 位，DRP 时钟，本例取 50 MHz。
        .RESET(i_reset),                    // 1 位，高有效复位。
        .DEN(i_read),                       // 1 位，发起一个 DCLK 周期的读请求。
        .DADDR(7'h00),                      // 7 位，温度状态寄存器地址。
        .DWE(1'b0),                         // 1 位，固定为只读访问。
        .DI(16'b0),                         // 16 位，未使用的写数据。
        .DRDY(o_valid),                     // 1 位，本次 DRP 读完成。
        .DO(status_word),                   // 16 位，温度码位于高 12 位。
        .CONVST(1'b0),                      // 1 位，使用内部传感器与连续转换，未使用此外部输入。
        .CONVSTCLK(1'b0),                   // 1 位，使用内部传感器与连续转换，未使用此外部输入。
        .VN(1'b0),                          // 1 位，使用内部传感器与连续转换，未使用此外部输入。
        .VP(1'b0),                          // 1 位，使用内部传感器与连续转换，未使用此外部输入。
        .VAUXP(16'b0),                      // 16 位，使用内部传感器与连续转换，未使用此外部输入。
        .VAUXN(16'b0),                      // 16 位，使用内部传感器与连续转换，未使用此外部输入。
        .BUSY(),                            // 1 位，转换忙，本例不使用。
        .CHANNEL(),                         // 5 位，正在转换的通道，本例不使用。
        .EOC(),                             // 1 位，转换结束，本例不使用。
        .EOS(),                             // 1 位，序列结束，本例不使用。
        .OT(),                              // 1 位，过温报警，本例不使用。
        .ALM(),                             // 8 位，报警组，本例不使用。
        .JTAGBUSY(),                        // 1 位，JTAG 访问忙，本例不使用。
        .JTAGLOCKED(),                      // 1 位，JTAG 锁定，本例不使用。
        .JTAGMODIFIED(),                    // 1 位，JTAG 修改状态，本例不使用。
        .MUXADDR()                          // 5 位，外部模拟复用选择，本例不使用。
    );
endmodule
```

## 输入与预期

等待内部温度转换完成后发一次 DEN，DRDY 有效时采样 DO[15:4]。图中的 980 为示意十六进制码，等待段省略，不代表固定温度或固定转换延迟。

![本例时序](xadc-timing.svg) · [WaveDrom 源文件](xadc-timing.json)

[AMD UG480，温度寄存器](https://docs.amd.com/r/en-US/ug480_7Series_XADC/Analog-Inputs) · [AMD UG953 · XADC](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/XADC)
