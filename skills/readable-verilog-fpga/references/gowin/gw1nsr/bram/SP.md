# Gowin SP：单端口 BSRAM 的字地址与写掩码

**适用目标**　gowin / GW1NSR / bram。BSRAM 的 `SP`、`SDP`、`DP` 是不同端口模式，`DPX9` 涉及 9 位组织，核对选定密度是否提供。

GW1N/GW2A 的 B-SRAM 示例取 BIT_WIDTH=8，为 2048×8、同一时钟访问。更宽的模式还会将低地址位用于 byte enable，不能把本例拼接原样用于所有宽度。

## 用途

用 Gowin 的单端口块 RAM 存放按字寻址的数据。适合访问端可以轮流读写的缓存；本例将逻辑字地址对齐到所选物理位宽。

## 端口与参数

| formal 或参数 | 方向/设置 | 使用方法 |
|---|---|---|
| AD | 入 14 | 8 位模式字地址 [10:0] 送 AD[13:3] |
| DI、DO | 入/出，各 32 位 | 8 位模式用低 8 位 |
| BLKSEL、BLK_SEL | 入 3、参数 3 位 | 正常访问时二者匹配 |
| CLK、CE、WRE | 入，各 1 | 使能时上升沿读或写 |
| OCE、RESET | 入，各 1 | OCE 控制额外输出寄存级；RESET 复位输出 |
| READ_MODE、WRITE_MODE | 0、0 | 省去输出流水，例子只在独立读周期检查输出 |

## 接线与时序

先选 RAM 模式再算物理地址。字 1 的 AD 为 14'h0008，若将字地址直接送 AD，地址 0 和 1 可能访问同一字。9 位组织使用 SPX9 对应模板。

```verilog
module sp_example(
    input wire clk,
    input wire en,
    input wire we,
    input wire [10:0] word_addr,
    input wire [7:0] wr_data,
    output wire [7:0] rd_data
);

    // 单个 8 位字对应 8 个物理位地址。
    wire [31:0] q_bus;
    SP #(
        .BIT_WIDTH(8),             // 参数，每字 8 位，对应 2048 字。
        .READ_MODE(1'b0),          // 参数，关闭额外输出寄存级。
        .WRITE_MODE(2'b00),        // 参数，写周期不请求新的有效读结果。
        .BLK_SEL(3'b000)           // 参数，设置本块有效片选编码为 000。
    )u_words(
        .CLK(clk),                 // 1 位，上升沿进行同步存取。
        .CE(en),                   // 1 位，访问使能，为低时不接受新的读写。
        .WRE(we),                  // 1 位，为高写，为低读。
        .AD({word_addr, 3'b000}),  // 14 位，11 位字地址左移三位，匹配 8 位组织。
        .DI({24'b0, wr_data}),     // 32 位，将 8 位用户数据接 32 位物理输入低位。
        .DO(q_bus),                // 32 位，32 位物理输出，本例读取低 8 位。
        .BLKSEL(3'b000),           // 3 位，固定 000，与本块配置的 BLK_SEL 匹配。
        .OCE(1'b1),                // 1 位，输出寄存器使能恒高。
        .RESET(1'b0)               // 1 位，读通路复位固定无效。
    );
    assign rd_data = q_bus[7:0];
endmodule
```

## 输入与预期

![本例时序](sp-timing.svg)

[WaveDrom 源文件](sp-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

写字 0=0x13、1=0xA5、2047=0x7E，读回 1、0、2047，逐沿检查 A5、13、7E。保持 CE=0 一个周期，地址虽变不计为读。使用实际 Gowin 仿真库验证读输出级数。

[Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf) · [GitHub · Gowin 映射](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/brams_map.v)

### 本系列依据

- [Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf)
- [GW1N 系列数据手册](https://www.gowinsemi.com/upload/database_doc/1752/document/695567e1b53d5.pdf)
- [GitHub · Yosys Gowin 声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
