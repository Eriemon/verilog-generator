# SB_SPRAM256KA

**适用目标**　lattice/ice40-ultraplus / spram。

UltraPlus 的 256 Kbit 单端口块，容量为 16K × 16。两端口 EBR 应另查 SB_RAM40_4K。

## 用途

用 iCE40 UltraPlus 的大容量单端口 RAM 保存采样记录或帧数据。读写共用访问端口，适合能按周期轮流读写、又需要按四位一组更新数据的缓存。

## 完整示例

```verilog
module sb_spram256ka_example(
    input wire i_clk,
    input wire i_select,
    input wire i_write,
    input wire [13:0] i_addr,
    input wire [15:0] i_word,
    input wire [3:0] i_mask,
    output wire [15:0] o_word
);

    SB_SPRAM256KA u_core(
        .ADDRESS(i_addr),                   // 14 位，16384 个字的字地址。
        .DATAIN(i_word),                    // 16 位，待写入的四个半字节。
        .MASKWREN(i_mask),                  // 4 位，每个高位使能对应的四位数据。
        .WREN(i_write),                     // 1 位，高写低读。
        .CHIPSELECT(i_select),              // 1 位，选中本块。
        .CLOCK(i_clk),                      // 1 位，同步访问上升沿。
        .STANDBY(1'b0),                     // 1 位，关闭待机模式。
        .SLEEP(1'b0),                       // 1 位，关闭睡眠模式。
        .POWEROFF(1'b1),                    // 1 位，保持供电；拉低会丢失内容。
        .DATAOUT(o_word)                    // 16 位，读沿后的输出，写沿结果忽略。
    );
endmodule
```

## 输入与预期

保持片选，固定地址 3。全写 1234，读回，再用 MASKWREN=0010 写 00A0，最后应读到 12A4。

![本例时序](sb_spram256ka-timing.svg) · [WaveDrom 源文件](sb_spram256ka-timing.json)

[Lattice iCE40 UltraPlus 数据手册，SPRAM](https://www.latticesemi.com/-/media/LatticeSemi/Documents/DataSheets/iCE/FPGA-DS-02008-2-4-iCE40-UltraPlus-Family-Data-Sheet.ashx?document_id=51968#page=17)
