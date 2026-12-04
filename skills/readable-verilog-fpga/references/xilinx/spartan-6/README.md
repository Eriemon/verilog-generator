# Spartan-6 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `IODELAY2` 调节 I/O 延迟；源同步边沿和 DQS 组按该代 ISE 模板选取。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 用 ISE CORE Generator 的 FIFO Generator 选择两侧时钟和 BRAM 实现。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | `RAMB16BWER`/`RAMB8BWER`，核对数据宽度、奇偶位和同步读时序。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | MCB 由对应 MIG 配置，`BUFPLL_MCB` 参与专用时钟路径；确定目标封装可用 MCB。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | `ISERDES2`/`OSERDES2` 属于 SelectIO；LXT 的硬收发器查 `GTPA1_DUAL`。 [serdes](serdes/serdes.md) · [ISERDES2](serdes/ISERDES2.md) · [OSERDES2](serdes/OSERDES2.md) |
| cdc | 使用目的时钟同步链或异步 FIFO，按 ISE 支持的属性与约束核查跨域。 [cdc](cdc/cdc.md) |
| clock | 检查 `BUFIO2`、`BUFPLL` 和相关 PLL 的时钟覆盖区域。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) · [LUT6](lut/LUT6.md) · [LUT6_2](lut/LUT6_2.md) |
| carry | [CARRY4](carry/CARRY4.md) |

### 依据

- [ISE UG615 Spartan-6 HDL 原语库](https://docs.amd.com/api/khub/documents/vQtlI_b91BnfgS4vomaVZg/content)
