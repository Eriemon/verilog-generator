# Flash 接口设计

## 模块边界

示例 flash_access_port 是编程/读取请求层。依据料号、容量、保护区与启动用途确定 [SPI-NOR](spi-nor.md) 或 [ONFI-NAND](onfi-nand.md)。

## 位宽与参数

示例字节地址 C_ADDR_BITS=24、写数据 8 位；擦除块、编程页与用户数据口宽度独立。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_flash_addr / i_flash_write_data | 输入，C_ADDR_BITS / 8 位 | 本地请求被接受时锁存地址与码字。 |
| i_flash_req / o_flash_ready / o_flash_done | 入/出/出，各 1 位 | 上升沿 req、ready 同高接受；done 为器件操作完成事件。 |

</div>

## 功能实现

先取得地址模式、页大小和忙时允许的命令，区分写入缓冲、开始编程、状态确认及读回校验。

## 输入组合与预期效果

- 请求已接受但器件仍忙时不能报告编程完成；跨页操作核对地址推进和保护边界。

参考：[ONFI 规范](https://onfi.org/files/onfi_2_2-gold.pdf)。
