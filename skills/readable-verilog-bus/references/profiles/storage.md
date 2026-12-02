# 存储器、持久存储与卡接口
先确定 FPGA 面对裸芯片、控制器用户口还是块设备，分别确认地址单位、物理线宽、逻辑块大小及完成条件。

## Flash
根据芯片型号选择 NOR/NAND、控制通道及几何参数。

详细设计：[Flash](storage/flash.md)

## SPI-NOR | Serial NOR | QSPI-NOR
分开操作码、地址、dummy 与数据的 lane 配置。

详细设计：[SPI-NOR](storage/spi-nor.md)

## ONFI-NAND | Raw NAND | NAND Flash
示例为异步 NAND 指令、地址与页数据复用接口。

详细设计：[ONFI-NAND](storage/onfi-nand.md)

## DDR2
区分控制器命令与 DQ/DQS 源同步引脚。

详细设计：[DDR2](storage/ddr2.md)

## DDR3
区分 DDR3 板级总线、PHY 校准与 UI 域握手。

详细设计：[DDR3](storage/ddr3.md)

## DDR4
明确 bank group、ACT# 和 DM/DBI 配置。

详细设计：[DDR4](storage/ddr4.md)

## HBM | High Bandwidth Memory
从封装内控制器用户口定位堆栈、通道和 pseudo-channel。

详细设计：[HBM](storage/hbm.md)

## SSD | Solid State Drive
先选 SATA 或 PCIe/NVMe，再定义块设备合同。

详细设计：[SSD](storage/ssd.md)

## SATA | Serial ATA
主机到 SATA 设备：先建链，再识别能力并发 ATA 命令。

详细设计：[SATA](storage/sata.md)

## NVMe | NVM Express
以 PCIe SSD 为例核对 SQ/CQ、doorbell、DMA 和完成顺序。

详细设计：[NVMe](storage/nvme.md)

## SDIO | SD I/O
枚举 SDIO Function，区分 CMD52/CMD53 及 Function 中断。

详细设计：[SDIO](storage/sdio.md)

## eMMC | Embedded MMC
根据 EXT_CSD 确认总线宽度、速率与分区。

详细设计：[eMMC](storage/emmc.md)
