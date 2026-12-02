# P-Channel 接口设计

## 模块边界

示例 `power_state_device` 为设备侧。双方先约定 PSTATE 各编码代表的状态及合法转移。

## 位宽与参数

示例 `C_PSTATE_WIDTH=4` 位、`C_PACTIVE_WIDTH=8` 位，按实际状态编码及活动指示映射选择，二者独立。PREQ、PACCEPT、PDENY 各固定 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_lpi_preq / i_lpi_pstate | 输入，1 / `C_PSTATE_WIDTH` 位 | 请求有效高，读取被请求状态。 |
| o_lpi_paccept / o_lpi_pdeny | 输出，各 1 位 | 高有效接受/拒绝；同次响应不能同时声明两者。 |
| o_lpi_pactive | 输出，`C_PACTIVE_WIDTH` 位 | 可达到的活动等级提示，不能代替完成握手。 |

</div>

## 功能实现

在请求期间保持目标状态语义；按 PREQ 与应答的完整返回序列结束一次转移。

## 输入组合与预期效果

- 目标睡眠但有未完成 DMA：按设计拒绝并保持原状态；排空后再次请求可接受，不得把第一次拒绝当成功。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
