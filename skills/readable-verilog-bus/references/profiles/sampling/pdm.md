# PDM 接口设计

## 模块边界

示例 pdm_mic_receiver 驱动数字麦克风时钟并接收比特流；双麦共线时用型号规定的左右选择与有效沿，防止两个器件同时驱动。

## 位宽与参数

数据引脚 1 位；本例时钟 3.072 MHz、抽取比 R=64 得 48 ksample/s，PCM 输出 24 位 signed。滤波器阶数、增益、内部位增长、截断和群时延单独定义。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_pdm_clk / i_pdm_data | 输出/输入，各 1 位 | 控制器出时钟，在麦克风指定有效沿取一位。 |
| o_pdm_pcm / o_pdm_pcm_valid | 出 24 位 signed/出 1 位 | 滤波器启动后按抽取周期提交 PCM。 |

</div>

## 功能实现

将位映射为 +1/−1，低通并抽取，按设计去直流、缩放与饱和。占空比检查用于测试，不能代替规定频响的抽取滤波器。

## 输入组合与预期效果

- 持续输入 1010… 时滤波器稳态接近零，偏高的一密度输出应为正；排除滤波启动瞬态再比较幅值和每秒样本数。

参考：[ST PDM 麦克风接口与滤波应用笔记](https://www.st.com/resource/en/application_note/dm00380469-interfacing-pdm-digital-microphones-using-stm32-mcus-and-mpus-stmicroelectronics.pdf)。
