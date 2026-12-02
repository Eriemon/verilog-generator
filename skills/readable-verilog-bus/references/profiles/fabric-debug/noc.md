# NoC 接口设计

## 模块边界

示例 noc_memory_client 从 PL 经 AMD Versal AXI NoC 访问 DDR。NMU 接受发起端流量，NSU 把流量送到目标；自研路由器的 flit/credit 端口不能直接移植到 AMD PL 顶层。

## 位宽与参数

示例 AXI 数据宽 128 位，WSTRB=16 位；地址、ID、时钟和 outstanding 深度取实际设计。内部 flit 宽度不从外部 AXI 位宽推断。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_noc_awaddr / o_noc_awvalid / i_noc_awready | 出/出/入，配置地址宽/1/1 位 | 本例为用户侧 AXI 发起端，AW 握手后仅表示地址被接受。 |
| o_noc_wdata / o_noc_wstrb / o_noc_wlast | 出 128/16/1 位 | 对应写数据拍。 |
| o_noc_wvalid / i_noc_wready | 出/入，各 1 位 | 两者在写时钟上升沿同高才接受 WDATA、WSTRB、WLAST。AW 可以先于或晚于该拍被接受。 |
| i_noc_bvalid / o_noc_bready / i_noc_bresp | 入/出/入，1/1/2 位 | 本地完成需匹配响应。 |

</div>

## 功能实现

上表节选写事务。完整 AXI4 端口（含 AW/AR 属性、ID、读数据和 RLAST）按 [AXI4](../amba/axi4.md) 及生成的 NoC IP 声明绑定；记录时钟、复位、地址段和启用通道。分别记录 initiator/target、地址路由、访问权限、跨域、QoS 和带宽约束。若任务是自研 NoC，则改为逐跳定义 VC、credit、包头、仲裁与死锁避免。

## 输入组合与预期效果

- 两端口同时写不同目标再改为同一目标，核对返回 ID 与数据正确性；延迟和公平性需要真实负载测量。

参考：[AMD PG313 NMU](https://docs.amd.com/r/en-US/pg313-network-on-chip/NoC-Master-Unit) · [NSU](https://docs.amd.com/r/en-US/pg313-network-on-chip/NoC-Slave-Unit)。
