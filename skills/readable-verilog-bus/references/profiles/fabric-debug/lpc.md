# LPC 接口设计

## 模块边界

示例 lpc_io_target 解码主机的 I/O 访问。确定实现 I/O、memory 或 firmware 哪类周期与可选信号。

## 位宽与参数

LAD[3:0] 复用开始、周期类型、地址、数据、TAR 和 SYNC；时钟和 LFRAME# 各 1 位。一个数据字节需要两个数据 nibble。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_lpc_lclk / i_lpc_lframe_n | 输入，各 1 位 | 按 LCLK 采样，低有效 frame 标记事务起点或中止条件。 |
| io_lpc_lad | 双向，4 位 | 仅在规定阶段驱动，TAR 流程交接所有权。 |

</div>

## 功能实现

以相位状态机区分地址和数据的 nibble 顺序；目标通过 SYNC 报告等待、完成或错误，按所支持周期解释编码。

## 输入组合与预期效果

- I/O 读插入等待 SYNC：主机只在合法数据阶段采两个 nibble；在 TAR 周期检查无双向争用。

参考：[Intel Low Pin Count Interface Specification](https://www.intel.com/content/dam/www/program/design/us/en/documents/low-pin-count-interface-specification.pdf)。
