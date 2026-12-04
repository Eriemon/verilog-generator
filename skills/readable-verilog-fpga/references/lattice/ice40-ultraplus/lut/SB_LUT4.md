# SB_LUT4 · 4 输入组合译码

**适用目标**　lattice / iCE40 UltraPlus。可例化原语。本例实现 key[3:0] 等于 11 时输出 1。初始化表共有 16 位，最低序输入选择相邻两位中的一位。

## 用途

用 INIT 真值表实现一个最多依赖 4 个输入的组合函数。适合固定码字译码或多个控制条件的组合判断；各输入在表中的地址权重决定哪些输入组合会命中。

## 参数与连接

将输入依次映射到从低到高的真值表地址。

```verilog
module sb_lut4_example(
    input wire [3:0] key_bits,
    output wire hit
);

    // 将输入依次映射到从低到高的真值表地址。
    SB_LUT4 #(
        .LUT_INIT(16'h0800)   // 参数，只置真值表第 11 位，其他地址返回 0。
    )u_core(
        .I0(key_bits[0]),  // 1 位，地址权重 1，连接用户输入第 0 位。
        .I1(key_bits[1]),  // 1 位，地址权重 2，连接用户输入第 1 位。
        .I2(key_bits[2]),  // 1 位，地址权重 4，连接用户输入第 2 位。
        .I3(key_bits[3]),  // 1 位，地址权重 8，连接用户输入第 3 位。
        .O(hit)            // 1 位，单比特组合译码结果。
    );
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](sb_lut4-timing.svg)

[WaveDrom 源文件](sb_lut4-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

依次输入 10、11（二进制 1011）、12，hit 应为 0、1、0。遍历 0 到 15，逐项与 (key_bits == 11) 比较；用邻址和单热点可检出位序错误。

[Lattice iCE40 技术库](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206) · [SB_LUT4 公开模型](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)
