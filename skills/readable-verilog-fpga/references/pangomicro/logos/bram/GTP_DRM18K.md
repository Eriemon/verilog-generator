# GTP_DRM18K 与 GTP_DRM36K_E1：地址、片选和写使能

**适用目标**　pangomicro / Logos / bram。`GTP_DRM9K`/`GTP_DRM18K` 按端口模式选择，按 byte enable 与读写冲突设置实例参数。

本例的地址、写使能和端口常量已按当前系列展开。

## 用途

用 18 Kbit 块 RAM 建立片内双口字存储。适合读写双方需要各自给出地址、且写端需要保留未选中数据位的缓冲区。

## 端口与参数

| 用途 | DRM18K | DRM36K_E1 |
|---|---|---|
| 时钟/端口使能 | CLKA、CEA | CLKA、CEA |
| 字地址 | ADDRA[13:0] | ADDRA[15:0] |
| 输入/输出数据 | DIA/DOA 各 18 位 | DIA/DOA 各 36 位 |
| 写入 | WEA 1 位 | WEA 1 位，以及 BWEA[7:0]；B 口 BWEB[3:0]，按实际模式选有效位 |
| 地址保持 | ADDRA_HOLD | ADDRA_HOLD |
| 片选 | CSA[2:0] 与 CSA_MASK 匹配 | 按 36K 模式表连接 CSA 和掩码 |
| 读输出 | DOA_REG、ORCEA、RSTA | 另有 RSTA_VAL、ECC 与级联静态配置 |

## 接线与时序

以 PGL22G 的 1024 × 18 真双口为例。A 写、B 读；ADDRA[1:0] 选中对应 9 位 lane，字地址位于 [13:4]。

```verilog
module gtp_drm18k_example(
    input wire clk,
    input wire en_a,
    input wire en_b,
    input wire [1:0] we,
    input wire [9:0] a_addr,
    input wire [9:0] b_addr,
    input wire [17:0] din,
    input wire reset,
    output wire [17:0] q
);

    wire [17:0] read_bus;
    assign q = read_bus[17:0];

    GTP_DRM18K #(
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
        .SIM_DEVICE("PGL22G")            // 参数，使用 PGL22G 仿真行为。
    )u_mem(
        .DOA(),                          // 18 位，A 口读结果悬空。
        .DOB(read_bus),                  // 18 位，B 口读出有效低 18 位。
        .WWCONF(),                       // 1 位，A 写 B 读，无双写冲突监测需求。
        .DIA(din),                       // 18 位，A 口输入两个 9 位 lane。
        .DIB(18'b0),                     // 18 位，只读 B 口写数据固定为零。
        .ADDRA({a_addr, 2'b00, we}),     // 14 位，字地址按 ×18 对齐。低两位在写操作选通 9 位 lane。
        .ADDRA_HOLD(1'b0),               // 1 位，允许每次访问更新地址。
        .ADDRB({b_addr, 4'b0}),          // 14 位，字地址按 ×18 对齐。低两位在写操作选通 9 位 lane。
        .ADDRB_HOLD(1'b0),               // 1 位，允许每次访问更新地址。
        .CSA(3'b0),                      // 3 位，匹配本端口的零片选掩码。
        .CSB(3'b0),                      // 3 位，匹配本端口的零片选掩码。
        .CLKA(clk),                      // 1 位，同源访问时钟。
        .CLKB(clk),                      // 1 位，同源访问时钟。
        .CEA(en_a),                      // 1 位，A 口访问使能。
        .CEB(en_b),                      // 1 位，B 口访问使能。
        .WEA(|we),                       // 1 位，选中任一 lane 即写。
        .WEB(1'b0),                      // 1 位，B 口仅执行读操作。
        .ORCEA(1'b1),                    // 1 位，允许输出更新。
        .ORCEB(1'b1),                    // 1 位，允许输出更新。
        .RSTA(reset),                    // 1 位，同步复位输出，保留存储内容。
        .RSTB(reset)                     // 1 位，同步复位输出，保留存储内容。
    );
endmodule
```

## 输入与预期

PDS《DRM Based RAM IP》UG021002 第 14 页图 2-2 的 Normal Write 行为用 WaveDrom 重绘。先读 A0，随后写同址；该写沿 DOA 保持上次读结果，下一个读沿才显示 A1。此图说明原语 A 口的输出规则，下面的模块将 DOA 悬空并通过 B 口验收数据。

![Normal Write · A 口](normal-write-port-a.svg)

[WaveDrom 源文件](normal-write-port-a.json)

![本例时序](gtp_drm18k-timing.svg)

[WaveDrom 源文件](gtp_drm18k-timing.json)

同一时钟上升沿，q 在沿后取样。 对照 PDS《DRM Based RAM IP》UG021002 第 14 页图 2-2（Normal Write、无额外输出寄存）。图中以本例独立的 B 口检查存储内容。

对用户字地址 0、1、2 分别写 18'h12345、18'h2AAAA、18'h00003，再在独立读沿逆序读回。端口使能停一拍，用 scoreboard 只在有效读拍检查。双口同址写需要仲裁；36K 的 byte enable/级联/ECC 打开后要单独覆盖局部写和错误码。

[Logos DRM 指南](https://pangomicro.com/en/uploads/13549826_1711095796.pdf) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

### 本系列依据

- [Logos GTP 原语指南](https://pangomicro.com/en/uploads/41390768_1711095922.pdf)
- [Logos 数据手册](https://www.pangomicro.com/en/uploads/43087615_1711095655.pdf)
