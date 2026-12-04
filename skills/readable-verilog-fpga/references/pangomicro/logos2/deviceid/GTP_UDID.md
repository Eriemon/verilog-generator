# GTP_UDID

**适用目标**　pangomicro/logos2 / deviceid。

先 LOAD 一拍，再撤销 LOAD 并连续使 SE 有效 64 拍。模型在 LOAD 沿将 DO 置 1，采集数据时须从第一个移位沿开始。

## 用途

从器件硬件读取唯一标识，并通过串行移位口交给逻辑。适合板卡追踪或生产测试中需要识别同一设计下的不同 FPGA 个体。

## 完整示例

```verilog
module gtp_udid_example(
    input wire i_clk,
    input wire i_load,
    input wire i_shift,
    output wire o_bit
);

    GTP_UDID #(
        .UDID_WIDTH(64),                    // 参数，本例串行读 64 位。
        .UDID_CODE(96'h00000000_5A000000_00000000)// 参数，PDS 功能模型使用的示例值；实际 ID 随芯片变化。
    )u_core(
        .CLK(i_clk),                        // 1 位，在上升沿执行加载或移位。
        .DI(1'b0),                          // 1 位，从串行寄存器低位补零。
        .LOAD(i_load),                      // 1 位，优先加载器件标识。
        .SE(i_shift),                       // 1 位，加载撤销后逐位移出。
        .DO(o_bit)                          // 1 位，在移位沿后读取，从标识最高位开始。
    );
endmodule
```

## 输入与预期

用示例模型读出最高四位应为 0101。SE=0 且 LOAD=0 时 DO 保持。上板验证应与本颗芯片标识比较。

![本例时序](gtp_udid-timing.svg) · [WaveDrom 源文件](gtp_udid-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)
