# HME-P1 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 依据 P1 LVDS User Guide 与 P1P060 pinlist 核对输入输出、差分对与封装复用。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | P1 Family User Guide FIFO 提供专门入口；核对生成器的读时序、复位与独立时钟支持。 [HME_FIFO](fifo/HME_FIFO.md) |
| bram | P1P060 的 EMB 包含 18 Kb（2×9 Kb）块；依据 EMB 手册导出 RAM 例化模板。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | P1P060 列有 DDR2/3 controller + PHY；查封装表确认 DQ 宽度及专用脚占用，再生成包装。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | P1P060 产品表列硬 transceiver；按封装区分可用 lane、DDR 与参考时钟。 [serdes](serdes/serdes.md) |
| cdc | DDR 用户时钟、收发器用户时钟和 fabric 时钟分开；流数据用独立时钟 FIFO。 [cdc](cdc/cdc.md) · [HME_FIFO](fifo/HME_FIFO.md) |
| clock | P1 有增强 PLL 与时钟管理资源；按输入频率、反馈和复位条件选择配置。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |

### 依据

- [P1P060 数据表与文档](https://en.hercules-micro.com/index/index/core?id=13)
- [厂商分系列手册目录](https://www.hercules-micro.com/index/index/technology)
