# FIFO 包装：满空标志、有效读拍和双钟复位

**适用目标**　elitestek / Titanium / fifo。由 FIFO Core 生成接口；核对是否为 Legacy 核、是否独立时钟以及标志延迟。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

适用于目录里只给出 IP 配置入口的系列。以下是一个 16×8 等宽 FIFO 的业务合同，用生成包装的实际 formal 绑定。先确定核是标准同步读还是首字预显；同一段下游逻辑不能在两种配置间直接互换。

## 用途

将首字预显 FIFO 的队首和空标志接到下游 ready/valid 接口。适合下游会临时反压的读端，只有真正接受队首时才向 FIFO 发出消费请求。

## 端口与参数

| 用户信号 | 宽度与时钟 | 判定规则 |
|---|---|---|
| data_in、push | 8、1，写域 | push 且 !full 的写沿接收一个字 |
| full | 1，写域 | 写端反压，不跨域直接送读端 |
| q、pop | 8、1，读域 | pop 且 !empty 的读沿消费一个字 |
| empty | 1，读域 | 跨域 FIFO 的写入到非空有同步延迟 |
| valid、ready | 各 1，消费者域 | FWFT 时可直接表示队首有效；标准读须生成与 q 同拍的 valid |

## 接线与时序

上电先清两侧控制并独立解除复位，直到本域核允许访问再开放接口。标准读配置应为“已经发出的读取但尚未送到消费者的字”预留槽位；消费者的 ready 突然撤销不能覆盖这个字。

```verilog
module fifo_wrapper_example(
    input wire rd_domain_ready,
    input wire empty,
    input wire out_ready,
    input wire [7:0] q,
    output wire out_valid,
    output wire pop,
    output wire [7:0] out_data
);

    // 以下三行只用于首字预显的 FIFO。
    assign out_valid = rd_domain_ready && !empty;
    assign pop = out_valid && out_ready;
    assign out_data = q;
endmodule
```

## 输入与预期

![本例时序](fifo-wrapper-timing.svg)

[WaveDrom 源文件](fifo-wrapper-timing.json)

队列已有 A5、3C。观察连续读沿之前的 FWFT 队首，最后一个有效字在第三沿消费。

先只写 16 个递增字，写域置满后继续推第 17 字应被拒绝。读端先停两拍再取数，前 16 个字只各出现一次。另测在 almost_full 时停写、读一个字后写侧重新可用、空时读请求无效。比较顺序以真实写入/取出事件排队，不以跨域计数器瞬时差值作对拍。

[Altera DCFIFO 状态延迟](https://docs.altera.com/r/docs/683522/24.2/fifo-intel-fpga-ip-user-guide/fifo-output-status-flag-and-latency) · [Efinity FIFO 配置](https://www.efinixinc.com/support/ip/fifo.php)

### 本系列依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Titanium 原语表 EFX_RAM10](https://www.efinixinc.com/docs/efinity-quantum-ti-primitives-ug-v2.0.pdf)
- [Efinity Interface Designer 支持矩阵](https://www.efinixinc.com/docs/efinity-python-api-v8.5.pdf)
- [Ti375 数据手册](https://www.efinixinc.com/docs/titanium375-ds-v1.7.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)
