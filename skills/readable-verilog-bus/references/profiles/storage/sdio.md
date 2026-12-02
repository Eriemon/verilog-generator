# SDIO 接口设计

## 模块边界

示例 sdio_host 面对 SD I/O 卡；功能寄存器/FIFO 访问不是 SD memory 的块读写。

## 位宽与参数

CLK、CMD 各 1 位，DAT 常见 1/4 位。CMD52 对一个字节操作，CMD53 选择字节/块及固定/递增地址。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_sdio_clk / io_sdio_cmd / io_sdio_dat | 出/双向/双向，1/1/C_LANES 位 | 按命令、响应和数据阶段交接驱动。 |
| o_sdio_rsp_valid / o_sdio_error | 输出，各 1 位 | 本地完成和错误状态。 |

</div>

## 功能实现

确认 CCCR、FBR、总线速率、块大小和 DAT1 中断配置。校验 CRC、返回状态与超时。

## 输入组合与预期效果

- CMD52 写一个寄存器再读回；CMD53 固定地址读 FIFO，多字节不能递增寄存器地址。

参考：[SD Association SDIO 规范](https://www.sdcard.org/downloads/pls/)。
