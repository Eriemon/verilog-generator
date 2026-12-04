# EQ6HL45 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按 UG208 与所选封装的 I/O 标准分配单端/差分对，使用 EDA 实际生成的端口。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | BRAM 有 FIFO 工作模式；从该型号 IP 库核对接口、时钟模式和空满信号的有效拍。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | UG208 所述 BRAM 支持单口、简单双口、真双口、字节使能和多种读写冲突模式；formal 以该版本原语库为准。 [BRAM-read-first](bram/BRAM-read-first.md) |
| ddr | 建立外存需求前查板上颗粒和本系列可用控制器/PHY。片内 BRAM 的独立读写时钟不是外存接口。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 从数据手册核对 LVDS 以及是否提供专用 CDR/transceiver；缺少目标型号通道表时保留为待核实。 [serdes](serdes/serdes.md) |
| cdc | 选择独立时钟 BRAM 时仍需 CDC 控制，异步 FIFO 须核对指针同步及各域复位。 [cdc](cdc/cdc.md) |
| clock | 使用目标器件的 PLL 和全局时钟资源，IP 配置与输出约束应与具体器件一致。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |
| dsp | 乘法和专用运算资源。 [signed-mult-inference](dsp/signed-mult-inference.md) |

### 依据

- [中科亿海微器件与资源手册，EQ6HL45 条目](https://www.ehiway.cn/uploads_file/20241220/20241220184822_488.pdf#page=23)
- [亿海神针产品目录及器件选型](https://www.ehiway.cn/uploads_file/20221027/20221027150428_204.pdf#page=5)
