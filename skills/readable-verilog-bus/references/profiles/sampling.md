# 转换器、采样数据与数字信号处理
ADC/DAC 指数据转换方向；明确器件料号、引脚、配置口、样本码型及本地 DSP 口。JESD、源同步 LVDS、并行或 SPI 是不同的数字边界。

## AD-DA | AD/DA | ADC/DAC | 数据转换器
先选采集、回放或收发闭环，再为控制面和样本面分别选择实际传输。

详细设计：[AD/DA 选型](sampling/ad-da.md)

## ADC | AD | A/D
先界定转换器输出管脚、采样时刻和下游 DSP 样本事务。

详细设计：[ADC](sampling/adc.md)

## DAC | DA | D/A
确认更新沿、数字码型、模拟建立时间和欠载行为。

详细设计：[DAC](sampling/dac.md)

## Parallel-ADC | CMOS-ADC | Parallel ADC
示例为并行转换启动/BUSY/读选通型，不与自由运行数据时钟型混用。

详细设计：[Parallel-ADC](sampling/parallel-adc.md)

## Parallel-DAC | CMOS-DAC | Parallel DAC
示例为双通道并行 DAC 数字写入侧。

详细设计：[Parallel-DAC](sampling/parallel-dac.md)

## SPI-ADC | SAR-ADC-SPI
把 SAR 采样孔径与 SPI 串行读出分开。

详细设计：[SPI-ADC](sampling/spi-adc.md)

## SPI-DAC
区分 SPI 输入寄存器写入与 LDAC 或命令触发的模拟更新。

详细设计：[SPI-DAC](sampling/spi-dac.md)

## LVDS-ADC | ADC-LVDS
源同步串行 LVDS ADC 接口，核对数据对、DCO 和 FCO。

详细设计：[LVDS-ADC](sampling/lvds-adc.md)

## LVDS-DAC | DAC-LVDS
源同步 LVDS DAC 数字发送，核对数据和转发时钟方向。

详细设计：[LVDS-DAC](sampling/lvds-dac.md)

## JESD204
明确转换器端支持的 JESD204 版本、编码模式、lane 数和确定性延迟目标，再选 B/C 的具体入口。

详细设计：[JESD204](sampling/jesd204.md)

## JESD204B | JESD204-B
明确 ADC→FPGA RX 或 FPGA TX→DAC、传输层参数、subclass 和确定性延迟。

详细设计：[JESD204B](sampling/jesd204b.md)

## JESD204C | JESD204-C
先选编码模式、lane rate、扩展多块参数及确定性延迟方案。

详细设计：[JESD204C](sampling/jesd204c.md)

## DSP-Stream | DSP | 数字信号处理 | Fixed-Point Stream
项目内定点样本流，固定采样率或可反压模式须分别定义。

详细设计：[DSP-Stream](sampling/dsp-stream.md)

## IQ-Stream | I/Q | IQ
成对交付同一采样时刻的 I/Q 分量，固定符号、小数点和通道映射。

详细设计：[IQ-Stream](sampling/iq-stream.md)

## TDM | Audio TDM | TDM-Audio
多声道音频时隙总线，确认帧同步宽度、首位偏移、槽宽与有效样本位数。

详细设计：[TDM](sampling/tdm.md)

## PDM | PDM-Audio
一位脉冲密度流到 PCM 的采样、滤波和抽取。

详细设计：[PDM](sampling/pdm.md)
