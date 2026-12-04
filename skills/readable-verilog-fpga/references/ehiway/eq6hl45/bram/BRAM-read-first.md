# EQ6HL45 BRAM：512×16、读旧值与字节写入

**适用目标**　ehiway / EQ6HL45 / bram。UG208 所述 BRAM 支持单口、简单双口、真双口、字节使能和多种读写冲突模式；formal 以该版本原语库为准。

器件文档给出 BRAM 的宽度、byte enable、读写冲突模式；引用资料未给出可复核的 Verilog 原语声明。下面给出可直接综合的推断实现和 IP 配置对照。信号名均属于用户 wrapper。

## 用途

用可综合 RTL 描述按字节写入、按地址同步读出的缓存。适合先固定接口和读写同址时的可见值，再用目标器件的综合报告核对块 RAM 映射。

## 端口与参数

| 用户端口 | 方向/位数 | 对应 BRAM 配置 |
|---|---|---|
| clk、en | 入，各 1 | 单时钟、同步读；en=0 保持输出 |
| addr | 入 9 | 字地址 0..511；若上游按字节寻址，16 位对齐后右移一位 |
| data | 入 16 | 高低两字节写数据 |
| we | 入 2 | bit0 写低字节，bit1 写高字节 |
| q | 出 16 | 在有效上升沿之后得到该地址更新前的字 |
| 冲突模式 | READ FIRST | 同一端口同一沿读旧值；需要写穿透时更改模式与期望 |

## 接线与时序

EQ6HL45 支持 1/2/4/8/9/16/18/32/36 位组织。本例只用 16 位；实现后需看 BRAM 使用报告。如果 EDA 推断为寄存器阵列，使用 UG208 对应版本的 RAM IP 生成同规格包装，用同一计分板比较推断版与 IP 版。

```verilog
module bram_read_first_example(
    input wire clk,
    input wire en,
    input wire [1:0] we,
    input wire [8:0] addr,
    input wire [15:0] data,
    output reg [15:0] q
);

    // 单时钟；非阻塞读先观察该字的旧值，再提交各字节写入。
    reg [15:0] mem [0:511];
    always @(posedge clk) begin
        if (en && we[0]) mem[addr][7:0] <= data[7:0];
        if (en && we[1]) mem[addr][15:8] <= data[15:8];
    end
    // 下游用 valid 或读使能区分第一次有效读取。
    always @(posedge clk) begin
        if (en) q <= mem[addr];
    end
endmodule
```

## 输入与预期

![本例时序](bram-read-first-timing.svg)

[WaveDrom 源文件](bram-read-first-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

地址 7 先全写 A53C，下一拍 we=00 读得 A53C；同址 we=01、data=00E7，写入沿后 q 仍为 A53C，下一个读沿 q=A5E7。en=0 时改地址和输入，q 保持。若 IP 设为 WRITE FIRST，应更新冲突拍的期望；独立双时钟冲突不能沿用这张单钟真值表。

[亿海微 EQ6HL45 BRAM 模式与 UG208 索引](https://www.ehiway.cn/uploads_file/20241220/20241220184822_488.pdf#page=24)

### 本系列依据

- [中科亿海微器件与资源手册，EQ6HL45 条目](https://www.ehiway.cn/uploads_file/20241220/20241220184822_488.pdf#page=23)
- [亿海神针产品目录及器件选型](https://www.ehiway.cn/uploads_file/20221027/20221027150428_204.pdf#page=5)
