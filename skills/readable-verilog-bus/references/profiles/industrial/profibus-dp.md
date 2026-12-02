# PROFIBUS-DP 接口设计

## 模块边界

示例 profibus_dp_device 经 DP 控制器接入主站轮询。用 GSD 与实际模块配置对应输入/输出长度，非周期服务按版本另行约定。

## 位宽与参数

示例周期输入 4 字节、输出 2 字节，即从站应用给主站 32 位、从主站取 16 位。板上差分收发器的逻辑数据与 DE 各 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_profibus_dp_data_exchange / i_profibus_dp_watchdog | 输入，各 1 位 | 本例分别表示已进入数据交换与监视超时。 |
| i_profibus_dp_command / o_profibus_dp_feedback | 入 16 位/出 32 位 | 按当前站配置的字节序解包及锁存。 |

</div>

## 功能实现

主站参数化、配置匹配后才允许过程映像用于正常控制。独立跟踪轮询成功与应用采样更新，明确失联替代值由哪一层产生。

## 输入组合与预期效果

- 正确配置后按周期交换两个命令字节；故意配置为不同长度，应看到配置诊断并阻止错误解包。

参考：[PI PROFIBUS System Description](https://www.profibus.com/fileadmin/media/downloadsection/PROFIBUS_Systembeschreibung_ENG_web.pdf)。
