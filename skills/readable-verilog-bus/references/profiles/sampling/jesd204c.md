# JESD204C 接口设计

## 模块边界

示例 jesd204c_rx_adapter 选择 64b/66b，接收高速转换器输出。区分每 lane 的 GT、链路核、传输层与解包样本。与采用 8b/10b 的配置分开讨论启动序列。

## 位宽与参数

本例 M=4、N′=16、L=4、每转换器 1 GSPS；仅计 64b/66b 线路编码时每 lane 为 `4*16*1G/4*66/64=16.5 Gbit/s`。实际参数和额外开销按配置核对。样本侧每拍 P 组、每组 M×N 个有效位。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_jesd204c_link_clk / i_jesd204c_sysref | 输入，各 1 位 | 依据所选时钟/同步方式建立基准。 |
| i_jesd204c_lane_locked / i_jesd204c_aligned | 入 L 位/入 1 位 | 本地汇总各 lane 块锁定与跨 lane 对齐。 |
| o_jesd204c_samples / o_jesd204c_valid | 出 P×M×N 位/出 1 位 | 对齐后按映射表输出有效样本。 |

</div>

## 功能实现

64b/66b 路径核对同步头、扩展多块边界和 LEMC 关系；明确错误监测与失锁后的新数据起点。不要直接用 B 版的 K 字符训练序列作为 64b/66b 验收条件。

## 输入组合与预期效果

- 单 lane 块锁定而跨 lane 尚未对齐时禁止提交整组；重新建链多次，以同一输入标记测量确定性延迟。

参考：[Analog Devices JESD204C Primer](https://www.analog.com/en/resources/analog-dialogue/articles/jesd204c-primer-part1.html) · [JESD204B/C RX 核](https://developer.analog.com/docs/hdl/library/jesd204/axi_jesd204_rx/)。
