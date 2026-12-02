# DVP 接口设计

## 模块边界

示例 dvp_camera_capture 接收传感器。DVP 不是统一的颜色或极性合同，确认型号、寄存器设置、PCLK 边沿与 HREF/VSYNC 极性。

## 位宽与参数

本例 8 位数据口以两个有效字节组成 RGB565；若为 RAW10 并行口，可能每拍直接交 10 位。I²C/SCCB 配置与像素读取分开。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_dvp_pclk / i_dvp_href / i_dvp_vsync | 输入，各 1 位 | 本例上升沿采样、HREF 高收字节，VSYNC 指示帧边界。 |
| i_dvp_data / o_dvp_pixel | 入 8 位/出 16 位 | 本例高字节先行，凑齐发像素有效事件。 |

</div>

## 功能实现

在行/帧边界重置尚未配对的像素字节，若系统端会停顿则增加跨域 FIFO 并定义溢出策略。

## 输入组合与预期效果

- 有效两拍数据 F8、00 应得 RGB565 红色 F800；首字节后 HREF 撤销时丢弃残字，不与下一行首字节拼接。

参考：[Arducam 并行相机适配板](https://www.arducam.com/doc/Arducam_Parallel_Camera_Adapter_Board_DS.pdf)。
