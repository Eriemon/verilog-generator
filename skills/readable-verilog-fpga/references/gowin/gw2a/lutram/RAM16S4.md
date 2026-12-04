# RAM16S4

**适用目标**　gowin/gw2a / lutram。

GW2A 的分布式逻辑存储器，16 × 4，单地址端口。读不需要时钟，写在有效上升沿生效。

## 用途

在 Gowin 逻辑单元中实现 16 × 4 的可写小表，单地址端口同步写、异步读。适合运行时更新少量条目并立即查取当前地址值。

## 完整示例

```verilog
module ram16s4_example(
    input wire i_clk,
    input wire i_we,
    input wire [3:0] i_addr,
    input wire [3:0] i_word,
    output wire [3:0] o_word
);

    RAM16S4 #(
        .INIT_0(16'h0000),                  // 参数，初始化数据位 0 的十六个地址。
        .INIT_1(16'h0000),                  // 参数，初始化数据位 1 的十六个地址。
        .INIT_2(16'h0000),                  // 参数，初始化数据位 2 的十六个地址。
        .INIT_3(16'h0000)                   // 参数，初始化数据位 3 的十六个地址。
    )u_core(
        .AD(i_addr),                        // 4 位，选中 16 个字中的一个。
        .DI(i_word),                        // 4 位，四位写入数据。
        .WRE(i_we),                         // 1 位，高时允许写入。
        .CLK(i_clk),                        // 1 位，写入在上升沿生效。
        .DO(o_word)                         // 4 位，共享地址的异步读出字。
    );
endmodule
```

## 输入与预期

初始地址 0 为零。当前地址 3，在有效写沿存入 A，随后切到地址 0 再切回地址 3，应分别读到 0 和 A。

![本例时序](ram16s4-timing.svg) · [WaveDrom 源文件](ram16s4-timing.json)

[Gowin GW2A 器件手册](https://www.gowinsemi.com/upload/database_doc/1830/document/6831328fb9769.pdf#page=24) · [Yosys Gowin RAM16S4 行为声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
