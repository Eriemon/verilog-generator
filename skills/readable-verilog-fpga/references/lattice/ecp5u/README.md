# ECP5U 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | sysIO 按 bank 配置差分和三态；源同步接口另外配置 I/O 寄存器与 DQS 网络。 [ODDRX1F](ddio/ODDRX1F.md) |
| fifo | FIFO 或 FIFO_DC 是 EBR/逻辑组合生成的单时钟或双时钟 FIFO；核对输出延时与满标志。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | 物理 EBR 原语 `DP16KD`，18 Kbit；按数据宽度核对地址线、复位方式和 CS 编码。 [DP16KD](bram/DP16KD.md) |
| ddr | DDR 存储接口选 ECP5 内存控制器/PHY，DQS strobe 组与 PCB byte lane 对齐。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | LFE5U 使用源同步 I/O 和字对齐逻辑。专用 DCU 属于 UM/UM5G 系列。 [serdes](serdes/serdes.md) |
| cdc | 从接收字时钟跨入独立业务时钟时，用双钟 FIFO 传输数据流。 [cdc](cdc/cdc.md) |
| clock | EHXPLLL 和全局时钟网络；按输入频率与反馈比检查输出。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [IDDRX1F](ddio/IDDRX1F.md) · [ODDRX1F](ddio/ODDRX1F.md) |
| configuration | 配置通路和配置数据。 [USRMCLK](configuration/USRMCLK.md) |

### 依据

- [ECP5 器件资源矩阵](https://www.latticesemi.com/Products/FPGAandCPLD/ECP5)
- [ECP5 存储与 FIFO_DC 指南](https://media.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02204-1-6-ECP5-and-ECP5-5G-Memory-Usage-Guide.ashx?document_id=50466)
- [GitHub · Yosys ECP5 硬块声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/lattice/cells_bb_ecp5.v)
