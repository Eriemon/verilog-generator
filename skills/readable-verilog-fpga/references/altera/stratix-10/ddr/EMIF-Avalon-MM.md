# Stratix 10 EMIF：Avalon-MM 一拍写与延迟读返回

**适用目标**　altera / Stratix 10 / ddr。外部 DDR 查对应 EMIF IP。MX 的封装内存与通用 DDR 管脚/校准分别配置。

以 Stratix 10 生成例的单用户端口 _0 为例，采用 burstcount=1。物理 DQ/DQS 直连已配置的 PHY；此处的握手发生在 emif_usr_clk，与外存 CK 有确定的配置关系，但频率未必相同。

## 用途

在 EMIF 的 Avalon-MM 用户口区分写请求被接受、读请求被接受和读数据返回三个时刻。适合外部内存会施加反压、读响应延迟可变的主控逻辑。

## 端口与参数

| formal | 方向/宽度 | 握手规则 |
|---|---|---|
| local_cal_success、local_cal_fail | 出，各 1 | 校准成功后开放用户访问；失败时停止请求并保留诊断 |
| amm_address_0、amm_burstcount_0 | 入，按生成配置 | 地址单位依据接口元数据，单 beat 时 burstcount=1 |
| amm_write_0、amm_ready_0 | 入/出，各 1 | 在用户时钟上升沿同时有效才接收写 |
| amm_writedata_0、amm_byteenable_0 | 入，W、W/8 | byteenable 高表示写对应字节 |
| amm_read_0、amm_readdatavalid_0 | 入/出，各 1 | 读命令和返回数据分两次事件 |
| amm_readdata_0 | 出 W | 仅在 readdatavalid 的沿接收；示例接口没有读返回 ready |

## 接线与时序

将请求寄存到一项保持槽，ready=0 时保持地址、burstcount、byteenable、writedata 和请求类型。根据实际允许的在途数配置返回缓冲。不要把写命令被接受解释为 DRAM 写操作已经物理完成。

```verilog
module emif_avalon_mm_example(
    input wire amm_write_0,
    input wire amm_read_0,
    input wire amm_ready_0,
    input wire amm_readdatavalid_0,
    output wire wr_accept,
    output wire rd_accept,
    output wire rd_return
);

    // 在 EMIF 用户时钟沿使用这三个事件更新单事务状态。
    assign wr_accept = amm_write_0 && amm_ready_0;
    assign rd_accept = amm_read_0  && amm_ready_0;
    assign rd_return = amm_readdatavalid_0;
endmodule
```

## 输入与预期

![本例时序](emif-avalon-mm-timing.svg)

[WaveDrom 源文件](emif-avalon-mm-timing.json)

对写请求施加一拍反压，然后接受读请求，再返回有效读数据。

写沿 ready 序列 0、0、1 时只计一次写；之后提交相同地址读命令，ready 可先于 readdatavalid 拉高，返回拍才比较数据。取 byteenable 仅开低两字节，用不同高位旧值确认屏蔽有效；板测另保存校准状态和读回记录。

[Altera 生成例实际用户端口及采样时钟](https://docs.altera.com/r/docs/683741/24.1/external-memory-interfaces-stratix-10-fpga-ip-user-guide/observing-generated-traffic-with-signal-tap)

### 本系列依据

- [Stratix 10 GX/SX 嵌入存储](https://docs.altera.com/r/docs/683729/current/stratix-10-gx/sx-device-overview/internal-embedded-memory)
- [Stratix 10 MX 资源差异](https://docs.altera.com/r/docs/683149/current/stratix-10-mx-dram-system-in-package-device-overview/internal-embedded-memory)
