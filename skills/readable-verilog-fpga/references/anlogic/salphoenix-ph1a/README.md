# SALPHOENIX PH1A 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 分设备查看 MIPI-IO、用户 IO 与封装列，先确定引脚类型再生成 PHY。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 从 PH1A 的 FIFO 配置选择 eRAM 深宽比，并验证 full/empty 的更新拍。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | 本系列使用 eRAM-20K；先推断或生成 RAM IP 并检查映射，EG4 的 BRAM 黑盒不可直接迁移。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | DDR3/DDR4 接口宽度和速率按器件表选择，控制器及训练接口使用生成包装。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 器件表逐行列 SerDes 通道与速率，如 PH1A90SEG325 为 4 通道；锁定通道/refclk 后生成 IP。 [serdes](serdes/serdes.md) |
| cdc | 逻辑跨域用同步链或异步 FIFO。SerDes 恢复时钟和 fabric 总线之间单独定义跨域边界。 [cdc](cdc/cdc.md) |
| clock | PLL 和 DSP 数量分列于器件表；选择 IP 后检查时钟位置和时序。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |

### 依据

- [PH1A 型号资源对照](https://www.anlogic.com/product/fpga/phoenix/ph1a)
