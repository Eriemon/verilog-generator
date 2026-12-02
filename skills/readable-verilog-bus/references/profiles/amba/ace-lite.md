# ACE-Lite 接口设计

## 模块边界

示例 `ace_lite_dma_manager` 发起 I/O 一致性访问。管理端的有效请求属性用于让互连对其他缓存执行一致性动作。

## 位宽与参数

本例 ARADDR 为 `C_ADDR_WIDTH=40` 位，AR/AWDOMAIN 各 2 位、ARSNOOP 4 位、AWSNOOP 3 位（经典 ACE-Lite）。请求/返回握手各 1 位。使能事务类型由端点能力决定，不靠改变编码字段宽度表示。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_ace_lite_arsnoop / o_ace_lite_ardomain / o_ace_lite_araddr | 输出，4 / 2 / `C_ADDR_WIDTH` 位 | 随 ARVALID 的读地址传递一致性类型、域和地址。 |
| o_ace_lite_arvalid / i_ace_lite_arready / i_ace_lite_rvalid / o_ace_lite_rready | 出/入/入/出，各 1 位 | 分别确认请求和返回。 |
| o_ace_lite_awsnoop / o_ace_lite_awdomain | 输出，3 / 2 位 | 随写地址说明写一致性语义。 |

</div>

## 功能实现

核对该 Lite 端点允许的 snoop 编码；完整缓存管理端的 AC/CR/CD 被探测职责不直接移植到 DMA。

## 输入组合与预期效果

- CPU 持有修改后的缓存行，DMA 对该地址发一致性读：用一致性互连模型检查取得最新值，单端口 RAM 回环不足以证实这一点。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
