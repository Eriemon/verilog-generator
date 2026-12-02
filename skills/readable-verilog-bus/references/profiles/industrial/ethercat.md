# EtherCAT 接口设计

## 模块边界

示例 ethercat_pdi_adapter 接现有 EtherCAT SubDevice Controller。端口为本地过程映像，若自研 ESC 则另需处理在线转发、FMMU、SyncManager 等协议职责。

## 位宽与参数

工作计数器 WKC 为 16 位；PDO 映射由主站配置，示例输入/输出映像各 32 位。SYNC0 等同步事件各 1 位，按 DC 配置选用。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_ethercat_sync0 / i_ethercat_output_valid | 输入，各 1 位 | 同步事件与过程数据新鲜度分别判断。 |
| i_ethercat_output_image / o_ethercat_input_image | 入/出，各 C_IMAGE_BITS 位 | 以主站为参照：Outputs 给设备，Inputs 由设备返回。 |
| o_ethercat_input_commit | 输出，1 位 | 本例将完整应用快照一次性交给 ESC。 |

</div>

## 功能实现

在约定同步事件更新过程映像；核对状态机、看门狗与 PDO 有效条件。WKC 预期依命令和参与节点计算，不能把物理 link-up 当作应用数据有效。

## 输入组合与预期效果

- 一次更新跨两个本地写周期：只能在全部字段就绪后 commit，避免同一 PDO 混入两个周期的值。
- 周期报文消失后按约定撤销有效状态，测量看门狗延迟。

参考：[EtherCAT Technology Group 技术说明](https://www.ethercat.org/en/technology.html)。
