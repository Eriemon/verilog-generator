# LUT6 · 6 输入组合译码

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。可例化原语。本例实现 key[5:0] 等于 37 时输出 1。初始化表共有 64 位，最低序输入选择相邻两位中的一位。

## 用途

用 INIT 真值表实现一个最多依赖 6 个输入的组合函数。适合固定码字译码或多个控制条件的组合判断；各输入在表中的地址权重决定哪些输入组合会命中。

## 参数与连接

将输入依次映射到从低到高的真值表地址。

```verilog
module lut6_example(
    input wire [5:0] key_bits,
    output wire hit
);

    // 将输入依次映射到从低到高的真值表地址。
    LUT6 #(
        .INIT(64'h0000_0020_0000_0000)   // 参数，只置真值表第 37 位，其他地址返回 0。
    )u_core(
        .I0(key_bits[0]),  // 1 位，地址权重 1，连接用户输入第 0 位。
        .I1(key_bits[1]),  // 1 位，地址权重 2，连接用户输入第 1 位。
        .I2(key_bits[2]),  // 1 位，地址权重 4，连接用户输入第 2 位。
        .I3(key_bits[3]),  // 1 位，地址权重 8，连接用户输入第 3 位。
        .I4(key_bits[4]),  // 1 位，地址权重 16，连接用户输入第 4 位。
        .I5(key_bits[5]),  // 1 位，地址权重 32，连接用户输入第 5 位。
        .O(hit)            // 1 位，单比特组合译码结果。
    );
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](lut6-timing.svg)

[WaveDrom 源文件](lut6-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

依次输入 36、37（二进制 100101）、38，hit 应为 0、1、0。遍历 0 到 63，逐项与 (key_bits == 37) 比较；用邻址和单热点可检出位序错误。

[AMD LUT 原语分类](https://docs.amd.com/r/en-US/ug574-ultrascale-clb/LUT-Primitives) · [UNISIM 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/LUT6.v)
