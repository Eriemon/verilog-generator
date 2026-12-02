# I3C 接口设计

## 模块边界

示例 i3c_sdr_controller 管理一条混合总线。记录 CCC、ENTDAA、IBI 与热加入是否支持。

## 位宽与参数

SCL/SDA 各 1 位，动态地址 7 位，SDR 数据字节 8 位；PID 48 位用于识别目标。地址与数据阶段可能使用不同驱动方式。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_i3c_scl / io_i3c_sda | 出/双向，各 1 位 | 本例单活动控制器，按阶段切换开漏、推挽和释放。 |
| i_i3c_target_req / o_i3c_transfer_done | 输入/输出，各 1 位 | 本地仲裁请求及传输完成事件，不能代替线路 T-bit。 |

</div>

## 功能实现

按规范处理动态地址分配、仲裁和 SDR T-bit。不能把所有第九位均解释为 I²C ACK；兼容 I²C 目标需使用相应事务规则。

## 输入组合与预期效果

- 两个目标参与 DAA 后得到不同动态地址；目标提出 IBI 时检查其身份、接受/拒绝和下一次普通传输恢复。

参考：[MIPI I3C / I3C Basic](https://www.mipi.org/specifications/i3c-sensor-specification)。
