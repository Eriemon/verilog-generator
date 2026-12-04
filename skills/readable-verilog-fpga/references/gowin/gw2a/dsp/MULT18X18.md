# MULT18X18

**适用目标**　gowin/gw2a / dsp。

GW2A 的 18 × 18 有符号 DSP 乘法器。输入和中间寄存均旁路，输出在 CE 有效的时钟上升沿更新。

## 用途

在 Gowin DSP 中计算两个 18 位操作数的乘积。适合由时钟使能控制的乘法流水线，本例在有效沿更新 36 位结果，暂停时保持上一笔乘积。

## 完整示例

```verilog
module mult18x18_example(
    input wire i_clk,
    input wire i_en,
    input wire i_reset,
    input wire [17:0] i_a,
    input wire [17:0] i_b,
    output wire [35:0] o_product
);

    MULT18X18 #(
        .AREG(1'b0),                        // 参数，A 输入直通。
        .BREG(1'b0),                        // 参数，B 输入直通。
        .PIPE_REG(1'b0),                    // 参数，旁路乘法器中间寄存。
        .OUT_REG(1'b1)                      // 参数，输出增加一级寄存。
    )u_core(
        .A(i_a),                            // 18 位，A 数据输入。
        .B(i_b),                            // 18 位，B 数据输入。
        .ASIGN(1'b1),                       // 1 位，按有符号数解释 A。
        .BSIGN(1'b1),                       // 1 位，按有符号数解释 B。
        .ASEL(1'b0),                        // 1 位，选择本地 A 输入。
        .BSEL(1'b0),                        // 1 位，选择本地 B 输入。
        .SIA(18'b0),                        // 18 位，A 级联输入未使用。
        .SIB(18'b0),                        // 18 位，B 级联输入未使用。
        .SOA(),                             // 18 位，A 级联输出留空。
        .SOB(),                             // 18 位，B 级联输出留空。
        .CLK(i_clk),                        // 1 位，计算结果寄存时钟。
        .CE(i_en),                          // 1 位，结果寄存器的更新使能。
        .RESET(i_reset),                    // 1 位，清除寄存器。
        .DOUT(o_product)                    // 36 位，有符号全精度乘积。
    );
endmodule
```

## 输入与预期

退出复位，第一沿送入 3 × 4，第二沿保持 CE 低并改输入，输出仍为 12；第三沿使能并送 −2 × 5，应得到 −10。图中输出为沿后值。

![本例时序](mult18x18-timing.svg) · [WaveDrom 源文件](mult18x18-timing.json)

[Gowin GW2A 系列 DSP 资源](https://www.gowinsemi.com/upload/database_doc/1830/document/6831328fb9769.pdf#page=30) · [Gowin DSP UG287，MULT18X18](https://www.gowinsemi.com/upload/database_doc/8/document/5a0e570a988c0.pdf#page=23)
