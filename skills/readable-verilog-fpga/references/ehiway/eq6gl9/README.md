# EQ6GL9 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按该芯片数据和 pinlist 选 I/O 电压和标准；产品目录同时列有其他器件，核对表头。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 选择该型号支持的 FIFO 软核或 RAM 加指针，按目标工程验证深宽及满/空边界。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | EQ6GL9 产品表列 4.5 Kb 嵌入式存储单元，先用推断模板检查映射和读延迟。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | 公开资源表不足以指定 DDR PHY；要求外存时补齐确切器件、控制器资料及板级连接。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 有专用高速 lane 的结论需来自 EQ6GL9 的封装/收发器文档。普通 I/O 用源同步时序核对。 [serdes](serdes/serdes.md) |
| cdc | 单比特信号用目的域同步链，多比特按握手或双时钟 FIFO 交付；单独约束异步时钟。 [cdc](cdc/cdc.md) |
| clock | 产品表给出 PLL；相位、分频和时钟网络按该 part 的 IP 工具核对。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |

### 依据

- [亿海神针产品目录及器件选型](https://www.ehiway.cn/uploads_file/20221027/20221027150428_204.pdf#page=5)
- [厂商产品与下载入口](https://www.ehiway.cn/)
