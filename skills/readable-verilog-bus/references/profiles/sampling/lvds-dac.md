# LVDS-DAC 接口设计

## 模块边界

示例 dac_lvds_tx 对接 AD9122 类双通道 DAC。确认字/字节/半字节等输入模式、I/Q 交织和时钟源。

## 位宽与参数

所举器件双通道各 16 位；按 AD9122 选择字/字节/半字节模式时 C_LANES 分别为 16/8/4；本例字节模式取 8 对，另列每沿分段和 DCI 速率。例：每 I/Q 对 32 个有效位，不能直接解释为 32 对引脚。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_dac_dci_p / o_dac_dci_n | 输出，各 1 位 | FPGA 向 DAC 提供数据接口时钟，采样沿按模式配置。 |
| o_dac_data_p / o_dac_data_n | 输出，各 C_LANES 位 | 差分数据对，在专用 ODDR/串化与差分输出资源上发出。 |
| o_dac_frame_p / o_dac_frame_n | 输出，各 1 位 | 根据信号模式标记帧/同步；具体相位以器件图为准。 |

</div>

## 功能实现

把 I/Q 和分段映射到精确的 lane×edge 表；复位释放后重新确认 FRAME 与首个数据字。采样尺度由数字插值、DAC 时钟和模拟通路共同决定。

## 输入组合与预期效果

- I=0x1234、Q=0xABCD，逐沿重组应还原同一 I/Q 对；交替单通道激励有助区分 I/Q 互换与字节互换。

参考：[AD9122 数字接口数据手册](https://www.analog.com/media/en/technical-documentation/data-sheets/AD9122.pdf)。
