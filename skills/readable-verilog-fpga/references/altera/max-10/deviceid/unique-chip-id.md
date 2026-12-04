# unique-chip-id

**适用目标**　altera/max-10 / deviceid。

在 Quartus 中选择 Unique Chip ID Intel FPGA IP，将生成实体命名为 max10_uid，并将生成的 IP 文件加入工程。模块名是本例指定的生成名称。

## 用途

通过 Quartus 生成的 IP 读取 MAX 10 的 64 位出厂芯片 ID。适合枚举或追踪板卡，主机应在 data_valid 有效后取值。

## 完整示例

```verilog
module unique_chip_id_example(
    input wire i_clk,
    input wire i_reset,
    output wire o_valid,
    output wire [63:0] o_id
);

    max10_uid u_core(
        .clkin(i_clk),                      // 1 位，按 IP 规格提供连续时钟。
        .reset(i_reset),                    // 1 位，高有效，至少保持一个周期。
        .data_valid(o_valid),               // 1 位，拉高后 ID 才可读取。
        .chip_id(o_id)                      // 64 位，本颗器件的只读 ID。
    );
endmodule
```

## 输入与预期

复位释放后 IP 自动读取。等待 data_valid 后采样 64 位 chip_id，该值保持到下一次复位或重配置；图中省略自动读取所需周期。

![本例时序](unique-chip-id-timing.svg) · [WaveDrom 源文件](unique-chip-id-timing.json)

[Intel MAX 10 Configuration User Guide，Unique Chip ID](https://www.intel.com/programmable/technical-pdfs/683865.pdf#page=21)
