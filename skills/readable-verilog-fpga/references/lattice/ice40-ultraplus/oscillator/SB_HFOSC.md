# SB_HFOSC

**适用目标**　lattice/ice40-ultraplus / oscillator。

使用 iCE40 UltraPlus 内部高频 RC 振荡器。关闭修调，采用默认工厂设置。

## 用途

用 iCE40 UltraPlus 的内部高频 RC 振荡器及分频器提供本地时钟。适合希望省去外部晶振的控制逻辑，应给上电起振留出时间。

## 完整示例

```verilog
module sb_hfosc_example(
    input wire i_power,
    input wire i_enable,
    output wire o_clk
);

    SB_HFOSC #(
        .CLKHF_DIV("0b10")                  // 参数，48 MHz 标称振荡频率除以 4。
    )u_core(
        .CLKHFPU(i_power),                  // 1 位，高有效，先开启振荡器电源。
        .CLKHFEN(i_enable),                 // 1 位，稳定后拉高，送出振荡时钟。
        .CLKHF(o_clk)                       // 1 位，本例标称 12 MHz。
    );
endmodule
```

## 输入与预期

先拉高 CLKHFPU，CLKHFEN 保持低至少 100 μs，再使能输出。图中省略上电等待，只画稳态使能窗口；频率允许器件数据手册规定的偏差。

![本例时序](sb_hfosc-timing.svg) · [WaveDrom 源文件](sb_hfosc-timing.json)

[Lattice SiliconBlue Technology Library，iCE40 UltraPlus 专用宏](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/SBTICETechnologyLibrary201612.ashx?document_id=51997#page=162)
