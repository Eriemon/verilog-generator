# CARRY8 · 专用加法进位链

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。本例一次相加两个 8 位无符号数及 cin。各位传播条件为 a XOR b。传播为 0 时两个操作数位相等，此时从 DI 取 a 即得到本位应产生的进位。

## 用途

用专用进位链实现多位加法、减法或比较中的逐位进位传播。适合算术路径需要利用相邻逻辑单元的快速级联，本例同时观察和位及各级进位。

## 参数与连接

CO 的最高位可送下一段 CI，O 为低位和。

```verilog
module carry8_example(
    input wire cin,
    input wire [7:0] a,
    input wire [7:0] b,
    output wire [7:0] sum_bits,
    output wire [7:0] carry_bits
);

    // CO 的最高位可送下一段 CI，O 为低位和。
    CARRY8 #(
        .CARRY_TYPE("SINGLE_CY8")   // 参数，级联为一个八位加法链。
    )u_core(
        .CI(cin),         // 1 位，来自前一级的进位；最低段可接常量 0。
        .CI_TOP(1'b0),    // 1 位，整条八位链工作，不开第二个独立四位进位。
        .S(a ^ b),        // 8 位，逐位传播选择。
        .DI(a),           // 8 位，传播无效时的进位源。
        .O(sum_bits),     // 8 位，逐位和，宽度与操作数相同。
        .CO(carry_bits)   // 8 位，每一位的进位，最高位为该段溢出。
    );
endmodule
```

## 采样与边界

本单元为组合逻辑。跨段串接会增加进位路径；若插寄存器，需一起延迟未处理的高位和 valid。

## 输入与预期

![本例时序](carry8-timing.svg)

[WaveDrom 源文件](carry8-timing.json)

组合结果在输入稳定后采样；多位加法的进位输入固定为零。

令 a 全 1、b=0、cin=1，期望 sum_bits 全 0、最高 CO 为 1。再送 a=3、b=1、cin=0，应得到 4；遍历小位宽与扩展一位的 RTL 加法逐项比较。

[AMD CARRY8](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/CARRY8)
