# Trion 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | GPIO/差分及 DDIO 在 Efinity Interface Designer 配置，引入其 fabric 侧接口。由 Resource Assigner 核对能使用 DDIO 的 pin。 [TRION_LVDS_TX](serdes/TRION_LVDS_TX.md) |
| fifo | Efinity FIFO Core 选择宽度、深度和时钟；已有 Legacy 核须按实际接口迁移。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | `EFX_RAM_5K` 为 Quantum Trion 存储原语；按读写时钟和写模式设置参数。 [EFX_RAM_5K](bram/EFX_RAM_5K.md) |
| ddr | 有无 DDR 硬接口取决于具体 T 系列型号和封装，在 Interface Designer 查 DDR block、用户端宽度和校准。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 按 Trion 接口手册查 LVDS TX/RX 及串化比；若任务需要带 CDR 的 transceiver，另核对 part 表。 [TRION_LVDS_TX](serdes/TRION_LVDS_TX.md) [TRION_LVDS_RX](serdes/TRION_LVDS_RX.md) |
| cdc | 单比特同步链用目的时钟；异步数据经双时钟 FIFO。板级 DDIO 采样仍按源同步约束。 [cdc](cdc/cdc.md) · [EFX_FF](register/EFX_FF.md) |
| clock | PLL 在 Interface Designer 绑定输入 pin 和输出时钟；按该工程输出时钟关系约束 fabric。 [pll](clock/pll.md) |
| lut | [EFX_LUT4](lut/EFX_LUT4.md) |
| register | 逻辑单元触发器与控制优先级。 [EFX_FF](register/EFX_FF.md) |
| dsp | 乘法和专用运算资源。 [EFX_MULT](dsp/EFX_MULT.md) |
| carry | [EFX_ADD](carry/EFX_ADD.md) |

### 依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Trion I/O 与 DDIO](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf)
- [Trion 原语表](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)
