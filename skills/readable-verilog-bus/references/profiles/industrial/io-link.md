# IO-Link 接口设计

## 模块边界

示例 iolink_master_port 在外部 IO-Link 主站收发器的逻辑侧。C/Q 为 24 V 工业端口，板上收发器负责电气驱动和保护。

## 位宽与参数

每端口逻辑 TX/RX 各 1 位；COM1/2/3 分别为 4.8/38.4/230.4 kbaud。PD 长度、数据含义和周期下限由设备/IODD 给出；例为 2 字节测量值。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_io_link_tx / i_io_link_rx | 出/入，各 1 位 | 本例收发器数字侧时序，极性和使能按实际器件。 |
| o_io_link_pd / o_io_link_pd_valid | 出 16 位/出 1 位 | 解码后只在数据有效时向控制域提交样本。 |

</div>

## 功能实现

逐端口处理唤醒、通信参数识别和周期交换；非周期读写与事件不能错当新样本。

## 输入组合与预期效果

- 端口已上电但尚未进入 OPERATE，不报告周期测量有效；运行中切断设备后按链路状态撤销有效并重新建立通信。

参考：[IO-Link Community 接口与系统规范](https://io-link-old.io-link.com/share/Downloads/Package-2024-released/IOL-Interface-Spec_10002_V114_Jun24.pdf)。
