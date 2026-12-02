# MIPI 接口设计

## 模块边界

示例相机到面板链路分别选 CSI-2 接收与 DSI 发送，中间用 [Video](video.md) 像素流。MIPI 是多个规范的组织与家族。

## 位宽与参数

例如 RAW10 相机有效像素 10 位、RGB888 面板像素 24 位；lane 数、每 lane 速率、每拍像素数另行约定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| 摄像头数据 | 相对 FPGA 为输入 | 选 CSI-2，再确认 D-PHY lane 或 C-PHY trio。 |
| 显示输出 | 相对 FPGA 为输出或按命令换向 | 选择 DSI 模式；器件配置还可能使用 I²C/I3C。 |

</div>

## 功能实现

先取得相机或面板支持的 Data Type、时序、速率和 PHY 模式，随后分别细化包头、像素打包和模拟引脚。

## 输入组合与预期效果

- “两 lane MIPI”仍需知道方向、协议、PHY 和像素格式，不能据此决定模块数据位宽。

参考：[MIPI Alliance 规范目录](https://www.mipi.org/current-specifications)。
