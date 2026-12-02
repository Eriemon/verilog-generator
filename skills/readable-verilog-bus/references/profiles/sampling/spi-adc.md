# SPI-ADC 接口设计

## 模块边界

示例 adc_spi_reader 对接 AD4000 类 SAR ADC；先选三线/四线模式、是否有 busy 指示、数据读取窗口。

## 位宽与参数

AD4000 数据样本为 16 位，SDO/SCK/CNV 各 1 位；寄存器配置帧另按器件字段定义。同系列不同料号的分辨率不能直接沿用。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_adc_cnv / o_adc_sck / i_adc_sdo | 出/出/入，各 1 位 | 本例由 CNV 上升沿触发转换，按选定模式在合法窗口用 SCK 读码。 |
| o_adc_sample / o_adc_valid | 出 16 位/出 1 位 | 收齐完整数据后提交并行结果。 |

</div>

## 功能实现

按 tCONV、tACQ 与串行传输时长预算周期；时间戳跟踪 CNV 对应的采样事件。读码的 MSB、尾位和附加状态位都须按实际配置处理。

## 输入组合与预期效果

- 两次 CNV 间施加不同样本码，检查首位与字长且每次只提交一字；不足合法采集时间的配置应在规格阶段指出。

参考：[AD4000 系列数据手册](https://www.analog.com/media/en/technical-documentation/data-sheets/ad4000-4004-4008.pdf)。
