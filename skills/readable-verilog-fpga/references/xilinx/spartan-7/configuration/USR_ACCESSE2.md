# USR_ACCESSE2

**适用目标**　xilinx/spartan-7 / configuration。

访问当前比特流中的 USR_ACCESS 字段，可作为构建标识。Vivado 用 BITSTREAM.CONFIG.USR_ACCESS 设置该字。与芯片出厂唯一 ID 分开使用。

## 用途

在用户逻辑中读取随比特流写入的 32 位构建标识。适合让主机查询当前加载的硬件版本，或在现场日志中区分不同构建。

## 完整示例

```verilog
module usr_accesse2_example(
    output wire [31:0] o_word,
    output wire o_cfg_clk,
    output wire o_valid
);

    USR_ACCESSE2 u_core(
        .CFGCLK(o_cfg_clk),                 // 1 位，配置逻辑时钟。
        .DATA(o_word),                      // 32 位，来自当前比特流 USR_ACCESS 字段的值。
        .DATAVALID(o_valid)                 // 1 位，USR_ACCESS 寄存器更新指示。
    );
endmodule
```

## 输入与预期

例如生成配置字 1234ABCD。配置更新后核对 DATA 的稳定值；图中示意写入事件，不假定业务复位后再出现 DATAVALID。

![本例时序](usr_accesse2-timing.svg) · [WaveDrom 源文件](usr_accesse2-timing.json)

[AMD UG953 · USR_ACCESSE2](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/USR_ACCESSE2)
