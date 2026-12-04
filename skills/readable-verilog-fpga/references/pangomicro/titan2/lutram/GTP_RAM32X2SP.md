# GTP_RAM32X2SP

**适用目标**　Pango Titan2 / lutram。

用 CLM 分布式 RAM 实现 32 × 2 存储。读写共用同一个地址。读地址改变后输出经组合延迟更新，可在用户侧另行寄存。

## 用途

用 CLM 分布式 RAM 保存 32 个 2 位条目，适合可在运行时更新的标志表或小型状态表。读写共用一个地址口，适合一次选择一个条目、读出后再按需修改的操作。

## 完整例化

```verilog
module gtp_ram32x2sp_example(
    output wire [1:0] o_data,
    input wire [1:0] i_data,
    input wire [4:0] i_addr,
    input wire i_clk,
    input wire i_write
);

    GTP_RAM32X2SP #(
        .INIT_0(32'b0),                   // 参数，初始化第 0 个数据位平面的全部字。
        .INIT_1(32'b0)                    // 参数，初始化第 1 个数据位平面的全部字。
    )u_core(
        .DO(o_data),                      // 2 位，当前读地址的组合输出。
        .DI(i_data),                      // 2 位，写沿前稳定的载荷。
        .ADDR(i_addr),                    // 5 位，读写共用字地址。
        .WCLK(i_clk),                     // 1 位，上升沿提交写操作。
        .WE(i_write)                      // 1 位，高时允许本次写。
    );
endmodule
```

## 输入与预期

地址 0 初始为 0，给地址 1 写入 1。关闭写使能后依次选择地址 1、0，输出应为 1、0。图中写沿观察同址输出时，取沿后稳定值。

![本例时序](gtp_ram32x2sp-timing.svg) · [时序图源文件](gtp_ram32x2sp-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_RAM32X2SP.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)
