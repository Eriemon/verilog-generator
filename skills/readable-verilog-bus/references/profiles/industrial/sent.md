# SENT 接口设计

## 模块边界

示例 sent_fast_rx 接传感器逻辑侧，确认 tick 范围、fast/slow channel 配置、CRC 版本、pause pulse 及电气前端。

## 位宽与参数

引脚 1 位；fast channel 每个 nibble 4 位，常用同步脉冲为 56 ticks、数据间隔为 12+n ticks。内部计时器位宽由系统频率和最大合法间隔决定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sent_pin / i_sent_clk | 输入，各 1 位 | 在本地时钟域捕获/同步下降沿并测周期间隔。 |
| o_sent_data / o_sent_valid / o_sent_crc_error | 出 4×C_NIBBLES 位/出 1/1 位 | 按选定传感器字段和 CRC 配置组帧。 |

</div>

## 功能实现

由同步脉冲估计当前 tick，再量化后续间隔；给出允许误差、状态 nibble 解释和重新锁定条件。

## 输入组合与预期效果

- 22 ticks 解码为 0xA，27 ticks 为 0xF；不在容差范围的脉冲或 CRC 错不能产生正常样本。

参考：[NXP SENT 接收接口 AN4852](https://www.nxp.com/docs/en/application-note/AN4852.pdf)。
