# HART 接口设计

## 模块边界

示例 hart_modem_port 连接 AD5700 类外置 modem，选半双工的有线 HART。FPGA 与 modem 交换 UART 位流和方向控制；4–20 mA 直流量、FSK 注入/提取及环路阻抗由模拟前端处理。

## 位宽与参数

TXD、RXD、RTS 与 CD 逻辑侧各 1 位；本地字符为 8 位，按 HART 串行格式处理校验和停止位。1200 bit/s 通信使用 1200/2200 Hz 两种音调，音调频率、波特率和电流测量 ADC 的采样率分别记录。

## 端口与采样

<div align="center">

| 示例端口 | 相对 FPGA 的方向与位宽 | 功能与极性 |
|:---:|:---:|:---:|
| o_hart_txd / i_hart_rxd | 出/入，各 1 位 | FPGA 发送接 modem 的 TXD 输入，接收来自 modem 的 RXD 输出。 |
| o_hart_rts_n / i_hart_carrier_detect | 出/入，各 1 位 | 此器件半双工模式下 RTS 低选择调制发送，高选择解调接收；CD 高表示检测到有效载波。 |

</div>

## 功能实现

按所选设备和主从角色处理前导、分隔符、地址、命令、字节数、数据和校验。切换发送方向后留足 modem 时序；最后一个字符结束后才切回接收。载波出现仅是接收候选，完整报文校验后才更新数字变量。

## 输入组合与预期效果

- CD=1 但报文尚未收齐：保持上一可信数字值；收到校验错误报文也不提交。
- 保持固定的模拟环流目标，同时交换数字查询与应答。RTL 验证字符和方向切换，模拟仪器另测环路直流和 FSK 幅度。

参考：[AD5700 数据手册与数字引脚表](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5700_5700-1.pdf)。
