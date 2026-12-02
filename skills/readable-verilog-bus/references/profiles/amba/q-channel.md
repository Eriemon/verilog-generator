# Q-Channel 接口设计

## 模块边界

示例 `peripheral_quiescence` 为设备侧。定义静止的充分条件，包括在途响应已交付。

## 位宽与参数

QREQn、QACCEPTn、QDENY、QACTIVE 均为 1 位。若有多个设备，可在上层将各设备的一位信号汇成向量；各设备握手仍独立。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_lpi_qreq_n / o_lpi_qaccept_n | 输入/输出，各 1 位 | 请求和接受均低有效；正常运行通常两者为高。 |
| o_lpi_qdeny / o_lpi_qactive | 输出，各 1 位 | 高分别表示拒绝和活动提示，QACTIVE 不是接受应答。 |

</div>

## 功能实现

在允许的状态序列中接受或拒绝静止；根据接口两端时钟关系处理异步握手。

## 输入组合与预期效果

- 空闲时 QREQn 下降，完成排空后 QACCEPTn 下降；忙且不能排空的拒绝路径检查 QDENY 拉高并完成规定的返回序列。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
