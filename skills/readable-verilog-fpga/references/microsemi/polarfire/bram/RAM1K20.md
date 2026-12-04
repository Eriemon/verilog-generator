# RAM1K20 的双端口 LSRAM 接线

**适用目标**　microsemi / PolarFire / bram。`RAM1K20` 为大块 RAM，`RAM64x12` 为小 RAM；按库表选模式、读写接口及寄存级。

PolarFire/PolarFire SoC 的 LSRAM 宏叫 RAM1K20；SmartFusion2/IGLOO2 使用 RAM1K18。两侧口可独立配置。此例为同钟、整字写、输出直通额外流水级，先分拍验证基本存取，再开启其他功能。

## 用途

将局部缓存映射到片内大容量 SRAM。适合需要按 lane 修改已存字、随后同步读回整字的场合，选择输出流水级时要同时确定消费数据的时钟沿。

## 端口与参数

| 用途 | RAM1K20 A 口 | RAM1K18 A 口 |
|---|---|---|
| 物理地址 | A_ADDR[13:0] 按选定宽度映射 | 1K×18 时 A_ADDR[13:4] 接 10 位字地址，低四位接零 |
| 数据 | A_DIN/A_DOUT 各 20 位 | A_DIN/A_DOUT 各 18 位 |
| 时钟与片选 | A_CLK、A_BLK_EN[2:0] | A_CLK、A_BLK[2:0] |
| 写控制 | A_WEN[1:0]，读使能 A_REN | A_WEN[1:0]，分 lane 写的合法组合随宽度变化 |
| 静态配置 | A_WIDTH、A_WMODE、A_BYPASS 等 | 采用同代宏的 WIDTH、WMODE 与输出流水配置 |
| 读输出复位 | A_DOUT_ARST_N、A_DOUT_SRST_N 低有效 | 按 RAM1K18 声明核对流水输出清除及其时钟 |

## 接线与时序

A 口按 1024 × 20 读写，关闭 ECC、旁路输出寄存器。每个写使能控制一个 10 位 lane。

```verilog
module ram1k20_example(
    input wire clk,
    input wire en,
    input wire [1:0] we,
    input wire [9:0] addr,
    input wire [19:0] din,
    output wire [19:0] q
);

    RAM1K20 u_mem(
        .A_CLK(clk),                     // 1 位，访问时钟。
        .A_ADDR({addr, 4'b0}),           // 14 位，十位字地址放在高位，低四位对齐。
        .A_WIDTH(3'b100),                // 3 位，静态配置为 1024 字。
        .A_BLK_EN({3{en}}),              // 3 位，三位全高选中该端口。
        .A_DIN(din),                     // 20 位，写入两个等宽 lane。
        .A_DOUT(q),                      // 20 位，读出两个 lane。
        .A_WEN(we),                      // 2 位，分别使能低半字与高半字。
        .A_WMODE(2'b00),                 // 2 位，写操作禁用写穿透。
        .A_DOUT_EN(1'b1),                // 1 位，常开输出使能。
        .A_DOUT_ARST_N(1'b1),            // 1 位，异步输出复位置无效。
        .A_DOUT_SRST_N(1'b1),            // 1 位，同步输出复位置无效。
        .A_BYPASS(1'b1),                 // 1 位，旁路输出寄存级。
        .A_REN(en),                      // 1 位，读使能。
        .B_CLK(clk),                     // 1 位，访问时钟。
        .B_ADDR(14'b0),                  // 14 位，十位字地址放在高位，低四位对齐。
        .B_WIDTH(3'b100),                // 3 位，静态配置为 1024 字。
        .B_BLK_EN(3'b000),               // 3 位，三位全高选中该端口。
        .B_DIN(20'b0),                   // 20 位，写入两个等宽 lane。
        .B_DOUT(),                       // 20 位，B 口未使用。
        .B_WEN(2'b00),                   // 2 位，分别使能低半字与高半字。
        .B_WMODE(2'b00),                 // 2 位，写操作禁用写穿透。
        .B_DOUT_EN(1'b1),                // 1 位，常开输出使能。
        .B_DOUT_ARST_N(1'b1),            // 1 位，异步输出复位置无效。
        .B_DOUT_SRST_N(1'b1),            // 1 位，同步输出复位置无效。
        .B_BYPASS(1'b1),                 // 1 位，旁路输出寄存级。
        .B_REN(1'b0),                    // 1 位，读使能。
        .ECC_EN(1'b0),                   // 1 位，关闭 ECC。
        .ECC_BYPASS(1'b1),               // 1 位，旁路纠错流水级。
        .BUSY_FB(1'b1),                  // 1 位，屏蔽调试端访问。
        .ACCESS_BUSY(),                  // 1 位，调试访问状态未使用。
        .DB_DETECT(),                    // 1 位，ECC 关闭，忽略双错标志。
        .SB_CORRECT()                    // 1 位，ECC 关闭，忽略单错标志。
    );
endmodule
```

## 输入与预期

读沿和输出级可对照 [PolarFire Family Fabric User Guide 的双口读波形](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/ProductDocuments/UserGuides/PolarFire_FPGA_PolarFire_SoC_FPGA_Fabric_UG_VD.pdf#page=17)，本例选非流水输出。

![本例时序](ram1k20-timing.svg)

[WaveDrom 源文件](ram1k20-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

依次在两个地址写 18'h15555、18'h2AAAA，关写后逐拍读回。两半字分别屏蔽时核对每一 lane 的有效位。打开读输出流水后，用延迟一拍的 valid 重新比对；仅复位输出后仍要能读回原地址内容。ECC 模式打开时另测单比特纠错及状态对齐。

[PolarFire Fabric UG · RAM1K20](https://www.microchip.com/content/dam/mchp/documents/FPGA/ProductDocuments/UserGuides/PolarFire_FPGA_PolarFire_SoC_FPGA_Fabric_UG_VD.pdf#page=102) · [RAM1K18 地址线与未用位](https://ww1.microchip.com/downloads/aemdocuments/documents/FPGA/swdocs/libero/sf2_mlg_2022_2.pdf#page=74)

### 本系列依据

- [PolarFire / PolarFire SoC Macro Library](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf)
- [PolarFire 控制器与 XCVR 发布资料](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/core-docs/Libero/pf_launch/Tool/libero_soc_polarfire_release_notes.pdf)
