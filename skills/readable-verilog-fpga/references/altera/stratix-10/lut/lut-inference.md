# lut-inference · 四输入单热点译码

**适用目标**　altera / Stratix 10。按该系列的 LE/ALM 由 Quartus 综合逻辑；查 Technology Map Viewer 的输入重排、常量折叠和 lut_mask。Cyclone V 的 ATOM 不能直接移到其他系列。

## 用途

用可综合的比较表达式描述固定码字译码。适合只关心命中条件、希望由目标综合工具选择 LUT 和输入排列的控制逻辑。

## 参数与连接

四位 key_bits 取自本模块接口；hit 只在十进制 11 有效。

```verilog
module lut_inference_example(
    input wire [3:0] key_bits,
    output wire hit
);

    // key_bits[0] 是最低权位，组合结果无读时钟、无复位。
    assign hit = (key_bits == 4'b1011);
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](lut-inference-timing.svg)

[WaveDrom 源文件](lut-inference-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

穷举 16 个输入，只在 1011 输出 1。以 {D,C,B,A}=key_bits 的位序表达时，等价 LUT 掩码为 16’h0800。综合允许交换物理输入，读网表时应同时还原输入排列和掩码。

[Quartus Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
