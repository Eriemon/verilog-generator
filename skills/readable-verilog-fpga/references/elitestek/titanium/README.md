# Titanium 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 在 Efinity 针对 Ti 型号配置 HSIO/GPIO。差分/延迟/gearbox 使用生成的 fabric 信号。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 由 FIFO Core 生成接口；核对是否为 Legacy 核、是否独立时钟以及标志延迟。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | `EFX_RAM10` 为可配置 10 Kbit 存储原语，读写端口的深宽可分别选择。 [EFX_RAM10](bram/EFX_RAM10.md) |
| ddr | 以 Ti 型号和 Efinity 版本的 DDR DRAM block 支持矩阵为准，检查管脚、电源及 PHY 初始化。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | Ti375 数据手册单列 transceiver，使用该料号的参考时钟与复位时序；其他 Ti 器件独立核对。 [serdes](serdes/serdes.md) |
| cdc | 恢复时钟跨入核心时钟时使用握手/异步 FIFO，状态锁定信号在目的域重新同步。 [cdc](cdc/cdc.md) |
| clock | PLL 从所选器件的 Interface Designer 导出；检查用户时钟和收发器时钟的来源。 [pll](clock/pll.md) |
| lut | [EFX_LUT4](lut/EFX_LUT4.md) |

### 依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Titanium 原语表 EFX_RAM10](https://www.efinixinc.com/docs/efinity-quantum-ti-primitives-ug-v2.0.pdf)
- [Efinity Interface Designer 支持矩阵](https://www.efinixinc.com/docs/efinity-python-api-v8.5.pdf)
- [Ti375 数据手册](https://www.efinixinc.com/docs/titanium375-ds-v1.7.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)
