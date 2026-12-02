# CHI 接口设计

## 模块边界

示例 `chi_rn_port` 位于请求节点的链路侧。明确 RN/HN/SN 类型、规范 Issue、各通道 flit 格式、节点及事务 ID 宽度。

## 位宽与参数

TXREQFLIT 取参数 `C_REQ_FLIT_WIDTH`，其值由所选 Issue、节点配置和完整 REQ 打包字段表导出，声明 `[C_REQ_FLIT_WIDTH-1:0]`。此处不指定通用数值；讨论时须取得对端参数并回填。例：部分 CMN-600AE 配置中 REQ 地址字段可为 44 或 48 位，二者都只是 flit 的一个字段。FLITV/LCRDV 各 1 位。[CMN-600AE 地址配置](https://documentation-service.arm.com/static/628cc37ab334256d9ea8a81c#page=64)

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_chi_txreqflitv / o_chi_txreqflit | 输出，1 / `C_REQ_FLIT_WIDTH` 位 | 请求 flit 有效高，发送前须有对应链路 credit。 |
| i_chi_txreqlcrdv | 输入，1 位 | 对端给 TXREQ 返回链路 credit。 |
| i_chi_rxrspflitv / i_chi_rxdatflitv | 输入，各 1 位 | 响应与数据在各自通道采样，按事务标识关联。 |

</div>

## 功能实现

分别记链路 credit、协议事务和重试资源；收到链路 credit 与收到事务完成是不同事件。完整 RN-F 还需 snoop 处理。

## 输入组合与预期效果

- 请求通道已用完 credit 时保持待发请求；重新获得可用 credit 后才发 flit。两笔读的数据乱序返回时按事务 ID 对号入座。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
