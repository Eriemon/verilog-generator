# SPI-DAC 接口设计

## 模块边界

示例 dac_spi_writer 采用 AD5683R 类精密 DAC。确认命令编码、SYNC 极性、采样沿及 LDAC 连线。

## 位宽与参数

所举器件为 16 位转换码，串行命令帧为 24 位；控制、数据和填充位的具体位置依命令表填写。不可按分辨率只移 16 个 SCK。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_dac_sync_n / o_dac_sclk / o_dac_sdin | 输出，各 1 位 | SYNC 低选中，数据在手册指定的边沿锁存。 |
| o_dac_ldac_n | 可选输出，1 位 | 低有效更新输入；固定接线时记录其对命令时序的影响。 |

</div>

## 功能实现

写输入寄存器和写后更新是不同操作；维护“命令已传完”和“输出已更新”两个事件。

## 输入组合与预期效果

- 先写输入寄存器并保持 LDAC 高，按所选命令旧 DAC 码保持；在允许的 LDAC 事件后才观察更新。用另一组直接更新命令对照。

参考：[AD5683R 系列数据手册](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5683R_5682R_5681R_5683.pdf)。
