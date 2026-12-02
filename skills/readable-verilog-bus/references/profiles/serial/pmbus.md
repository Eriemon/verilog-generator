# PMBus 接口设计

## 模块边界

示例 pmbus_monitor 作为主机只读监视电源器件；确认命令集、页、数据格式、PEC 与告警连接。

## 位宽与参数

线侧 SDA/SCL 各 1 位；例 READ_VOUT 返回 16 位 word，低字节先传。电压换算须结合 VOUT_MODE 与目标支持的格式。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| io_pmbus_sda / io_pmbus_scl | 双向，各 1 位 | 开漏拉低或释放，确认时钟延展与超时配置。 |
| i_pmbus_alert_n / o_pmbus_sample_valid | 入/出，各 1 位 | 告警低有效；本地完整校验后的读数才有效。 |

</div>

## 功能实现

区分 LINEAR11 的有符号指数/尾数和线性 VOUT 的参数来源。PAGE 状态属于当前设备；多页轮询要绑定器件、页和返回值。

## 输入组合与预期效果

- 器件声明 LINEAR16、指数 −9，读取原码 0x0200 得 1.0 V；相同原码若采用 DIRECT 格式，必须按器件系数换算。

参考：[PMBus 官方规范目录](https://pmbus.org/current-specifications/)。
