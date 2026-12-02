# 1-Wire 接口设计

## 模块边界

示例 onewire_master 接 DS18B20 类目标。确认标准/overdrive 速度、总线供电方式、器件数及命令序列。

## 位宽与参数

DQ 1 位；典型 1-Wire ROM ID 为 64 位。示例系统时钟生成时隙，计数宽由最大等待时间及系统频率推导。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_onewire_drive_low / i_onewire_dq | 出/入，各 1 位 | 驱动低或释放，读回实际总线电平。 |
| o_onewire_strong_pullup | 可选输出，1 位 | 本例外部受控强上拉，按寄生供电器件的转换要求启用。 |

</div>

## 功能实现

例如 DS18B20 标准速率下，主机复位拉低至少 480 µs；释放后目标通常等待 15–60 µs，再拉低 60–240 µs 表示 presence。按器件规定窗口检测，而非把任一低电平当 presence；读槽先由主机拉低启动，再释放并在采样窗口取值。强上拉期间禁止与低电平驱动争用。

## 输入组合与预期效果

- 目标存在时释放后看到 presence 低脉冲；无器件和总线永久卡低应给不同诊断。读取 scratchpad 后按器件 CRC 验证。

参考：[ADI DS18x20 微控制器接口](https://www.analog.com/en/resources/technical-articles/interfacing-the-ds18x20ds1822-1wire-temperature-sensor-in-a-microcontroller-environment.html)。
