# GW1NSR 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `IBUF`/`OBUF`/`IOBUF`；DDR I/O 和 IOLOGIC 支持要落实到 bank 和引脚。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | FIFO IP 选择单/双时钟、标准/FWFT 读模式，确认是否映射到 BSRAM。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | BSRAM 的 `SP`、`SDP`、`DP` 是不同端口模式，`DPX9` 涉及 9 位组织，核对选定密度是否提供。 [SP](bram/SP.md) |
| ddr | 特定 GW1NR 封装带存储；查具体器件片内/封装内 PSRAM 或外部控制器，不能据 GW1N 名称确定 DDR3。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 普通 IOLOGIC 有串并能力，如 GW1N 部分器件的 I/O 位置受限；与带 CDR 的高速串行通道分开。 [OSER8](serdes/OSER8.md) [IDES8](serdes/IDES8.md) |
| cdc | 单比特用目的域同步链；独立时钟数据通路用双时钟 FIFO 并验证空满标志的同步延迟。 [cdc](cdc/cdc.md) |
| clock | 按器件的 PLL 和全局时钟资源生成 IP，检查输入频率合法性。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) |

### 依据

- [Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf)
- [GW1N 系列数据手册](https://www.gowinsemi.com/upload/database_doc/1752/document/695567e1b53d5.pdf)
- [GitHub · Yosys Gowin 声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
