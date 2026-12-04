# cyclonev_lcell_comb · Cyclone V 普通 LUT 模式的 ATOM

**适用目标**　altera / Cyclone V。用于读写特定器件原子和核对 Quartus 网表。例子把 ALM 的普通组合输出配置为六输入地址 37 译码。

## 用途

用 Cyclone V 逻辑单元的组合通路实现查表译码。适合需要按物理输入的顺序核对 LUT 掩码，以及检查综合后组合节点输出的场合。

## 参数与连接

明确关闭扩展 LUT 和共享算术模式。

```verilog
module cyclonev_lcell_comb_example(
    input wire [5:0] key_bits,
    output wire hit
);

    // 明确关闭扩展 LUT 和共享算术模式。
    cyclonev_lcell_comb #(
        .lut_mask(64'h0000_0020_0000_0000),  // 参数，只选中地址 37。
        .extended_lut("off"),                // 参数，禁用额外输入路径。
        .shared_arith("off")                 // 参数，使用普通 LUT 通路。
    )u_core(
        .dataa(key_bits[0]),  // 1 位，普通 LUT6 模式，真值表地址权重 1。
        .datab(key_bits[1]),  // 1 位，普通 LUT6 模式，真值表地址权重 2。
        .datac(key_bits[2]),  // 1 位，普通 LUT6 模式，真值表地址权重 4。
        .datad(key_bits[3]),  // 1 位，普通 LUT6 模式，真值表地址权重 8。
        .datae(key_bits[4]),  // 1 位，普通 LUT6 模式，真值表地址权重 16。
        .dataf(key_bits[5]),  // 1 位，普通 LUT6 模式，真值表地址权重 32。
        .datag(1'b0),         // 1 位，普通六输入模式不用第七个输入。
        .cin(1'b0),           // 1 位，不使用进位输入。
        .sharein(1'b0),       // 1 位，不接共享运算链。
        .combout(hit),        // 1 位，普通组合结果。
        .sumout(),            // 1 位，本例不使用加法输出。
        .cout(),              // 1 位，本例不使用进位输出。
        .shareout()           // 1 位，本例不开共享算术。
    );
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](cyclonev_lcell_comb-timing.svg)

[WaveDrom 源文件](cyclonev_lcell_comb-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

依次送 36、37、38，应为 0、1、0；枚举全部 64 个地址。仿真时加载 cyclonev_atoms，与真实器件的 Fitter 网表核对所选模式。

[Cyclone V ATOM 接口与组合模式参考模型](https://github.com/YosysHQ/VlogHammer/blob/main/scripts/cells_cyclone_v.v)
