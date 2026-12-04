# GTP_DRM36K_E1

**适用目标**　Pango Titan2 / bram。

2048 × 18，同一时钟的真双口配置，A 写、B 读，输出不追加流水。每字的两个 9 位 lane 由 BWEA[1:0] 选通，测试避开跨端口同址读写碰撞。

## 用途

将按地址访问的数据保存在片内 36 Kbit 块 RAM 中。适合一端持续更新、另一端按独立地址读出的缓冲区；本例用两个 9 位写使能分别更新一个 18 位字的高、低半字。

## 完整例化

```verilog
module gtp_drm36k_e1_example(
    input wire clk,
    input wire en_a,
    input wire en_b,
    input wire [1:0] we,
    input wire [10:0] a_addr,
    input wire [10:0] b_addr,
    input wire [17:0] din,
    input wire reset,
    output wire [17:0] q
);

    wire [35:0] read_bus;
    assign q = read_bus[17:0];

    GTP_DRM36K_E1 #(
        .RAM_MODE("TRUE_DUAL_PORT"),     // 参数，两端口分别寻址，A 写、B 读。
        .DATA_WIDTH_A(18),               // 参数，A 口每字两个 9 位 lane。
        .WRITE_MODE_A("NORMAL_WRITE"),   // 参数，A 口使用普通写模式。
        .DOA_REG(0),                     // 参数，A 口旁路额外输出寄存级。
        .CSA_MASK(3'b000),               // 参数，A 口片选匹配 000。
        .DATA_WIDTH_B(18),               // 参数，B 口每字两个 9 位 lane。
        .WRITE_MODE_B("NORMAL_WRITE"),   // 参数，B 口使用普通写模式。
        .DOB_REG(0),                     // 参数，B 口旁路额外输出寄存级。
        .CSB_MASK(3'b000),               // 参数，B 口片选匹配 000。
        .RST_TYPE("SYNC"),               // 参数，时钟上升沿采样输出复位。
        .RAM_CASCADE("NONE"),            // 参数，单块独立寻址。
        .ECC_READ_EN("FALSE"),           // 参数，关闭读纠错。
        .ECC_WRITE_EN("FALSE")           // 参数，关闭写校验编码。
    )u_mem(
        .DOA(),                          // 36 位，A 口读结果悬空。
        .DOB(read_bus),                  // 36 位，B 口读出有效低 18 位。
        .DIA({18'b0, din}),              // 36 位，A 口输入两个 9 位 lane。
        .DIB(36'b0),                     // 36 位，只读 B 口写数据固定为零。
        .ADDRA({1'b1, a_addr, 4'b0}),    // 16 位，字地址按 ×18 对齐。最高位置 1。
        .ADDRB({1'b1, b_addr, 4'b0}),    // 16 位，字地址按 ×18 对齐。最高位置 1。
        .ADDRA_HOLD(1'b0),               // 1 位，允许每次访问更新地址。
        .ADDRB_HOLD(1'b0),               // 1 位，允许每次访问更新地址。
        .CSA(3'b0),                      // 3 位，匹配本端口的零片选掩码。
        .CSB(3'b0),                      // 3 位，匹配本端口的零片选掩码。
        .BWEA({6'b0, we}),               // 8 位，低两位分别更新 [8:0] 和 [17:9]。
        .BWEB(4'b0),                     // 4 位，B 口禁止写入。
        .CLKA(clk),                      // 1 位，同源访问时钟。
        .CLKB(clk),                      // 1 位，同源访问时钟。
        .CEA(en_a),                      // 1 位，A 口访问使能。
        .CEB(en_b),                      // 1 位，B 口访问使能。
        .WEA(|we),                       // 1 位，选中任一 lane 即写。
        .WEB(1'b0),                      // 1 位，B 口仅执行读操作。
        .ORCEA(1'b1),                    // 1 位，允许输出更新。
        .ORCEB(1'b1),                    // 1 位，允许输出更新。
        .RSTA(reset),                    // 1 位，同步复位输出，保留存储内容。
        .RSTB(reset),                    // 1 位，同步复位输出，保留存储内容。
        .CINA(1'b0),                     // 1 位，独立块关闭级联。
        .CINB(1'b0),                     // 1 位，独立块关闭级联。
        .INJECT_SBITERR(1'b0),           // 1 位，ECC 关闭，不注入错误。
        .INJECT_DBITERR(1'b0),           // 1 位，ECC 关闭，不注入错误。
        .ECC_SBITERR(),                  // 1 位，ECC 关闭，状态输出悬空。
        .ECC_DBITERR(),                  // 1 位，ECC 关闭，状态输出悬空。
        .ECC_RDADDR(),                   // 9 位，ECC 关闭，状态输出悬空。
        .ECC_PARITY(),                   // 8 位，ECC 关闭，状态输出悬空。
        .COUTA(),                        // 1 位，独立块关闭级联。
        .COUTB()                         // 1 位，独立块关闭级联。
    );
endmodule
```

## 输入与预期

地址 0、1 分别写 12345、2AAAA（十六进制），B 口逆序读回。再只使能 we[0]，将字 0 的低 9 位改为 055，高 9 位应保持不变。分别测试最高字地址位为 0 和 1 的两个字，以检出截断。

![本例时序](gtp_drm36k_e1-timing.svg) · [时序图源文件](gtp_drm36k_e1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_DRM36K_E1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)
