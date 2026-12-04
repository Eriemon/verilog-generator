# GTP_ROM256X1

**适用目标**　Pango Titan2 / rom。

256 × 1 异步只读表。每个 INIT 位平面按字地址索引。

## 用途

用逻辑单元保存 256 项、每项 1 位的固定查表结果，地址稳定后直接输出对应值。适合内容随配置确定的标志译码或控制常量表。

## 完整例化

```verilog
module gtp_rom256x1_example(
    output wire o_data,
    input wire [7:0] i_addr
);

    GTP_ROM256X1 #(
        .INIT(256'h8)                     // 参数，第 0 位数据只在地址 3 置 1。
    )u_core(
        .Z(o_data),                       // 1 位，稳定地址对应的常量字。
        .I0(i_addr[0]),                   // 1 位，字地址第 0 位。
        .I1(i_addr[1]),                   // 1 位，字地址第 1 位。
        .I2(i_addr[2]),                   // 1 位，字地址第 2 位。
        .I3(i_addr[3]),                   // 1 位，字地址第 3 位。
        .I4(i_addr[4]),                   // 1 位，字地址第 4 位。
        .I5(i_addr[5]),                   // 1 位，字地址第 5 位。
        .I6(i_addr[6]),                   // 1 位，字地址第 6 位。
        .I7(i_addr[7])                    // 1 位，字地址第 7 位。
    );
endmodule
```

## 输入与预期

依次选择地址 2、3、4；地址变化后等待组合延迟再比较。

![本例时序](gtp_rom256x1-timing.svg) · [时序图源文件](gtp_rom256x1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_ROM256X1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)
