# EFX_ADD

**适用目标**　elitestek/trion / carry。

Trion 逻辑单元中的一位加法器，输出和与进位；连续位通过 CO 到下一位 CI 形成进位链。

## 用途

在 Trion 逻辑单元内计算一位全加器的和与进位。适合把多位加法沿专用进位链展开，逐位检查输入进位的传播。

## 完整示例

```verilog
module efx_add_example(
    input wire i_a,
    input wire i_b,
    input wire i_cin,
    output wire o_sum,
    output wire o_cout
);

    EFX_ADD #(
        .I0_POLARITY(1'b1),                 // 参数，I0 原极性。
        .I1_POLARITY(1'b1)                  // 参数，I1 原极性。
    )u_core(
        .I0(i_a),                           // 1 位，本位被加数。
        .I1(i_b),                           // 1 位，本位加数。
        .CI(i_cin),                         // 1 位，低位传入进位。
        .O(o_sum),                          // 1 位，本位和。
        .CO(o_cout)                         // 1 位，送往高一位的进位。
    );
endmodule
```

## 输入与预期

枚举八种输入组合，比较 {o_cout,o_sum} 与两位无符号加法结果。保持 A=1，依次把 B、CI 设为 00、01、11，结果应为 01、10、11。

![本例时序](efx_add-timing.svg) · [WaveDrom 源文件](efx_add-timing.json)

[Efinix Trion Primitives User Guide，EFX_ADD](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf)
