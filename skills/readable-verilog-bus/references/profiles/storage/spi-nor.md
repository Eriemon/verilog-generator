# SPI-NOR 接口设计

## 模块边界

示例 spi_nor_controller 为主控，先核对 SPI/QSPI 模式、QE、寻址与 SFDP 能力。

## 位宽与参数

1-1-4 读示例：8 位 opcode、24 位地址走单线，数据每拍 4 位；大容量器件另定 4 字节地址模式。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_spi_nor_cs_n / o_spi_nor_sclk | 输出，各 1 位 | 片选低有效，按指令规定沿移位。 |
| io_spi_nor_dq | 双向，4 位 | 按阶段驱动或释放，dummy 不计入数据。 |

</div>

## 功能实现

写前校验 WEL，分割跨页 program，轮询 WIP/错误。需要把 0 改为 1 时，以实际擦除块为单位处理并保留其它有效内容。

## 输入组合与预期效果

- 假定页长 256 字节，从偏移 254 写 4 字节应拆成两次 2 字节编程；读回检测页内回卷。

参考：[Infineon SPI/QSPI NOR 数据手册](https://www.infineon.com/assets/row/public/documents/10/49/infineon-cyrs17b512-512-mb-64-mb-serial-nor-flash-spi-qspi-3-datasheet-en.pdf)。
