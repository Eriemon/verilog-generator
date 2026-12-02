# AXI 接口设计

## 模块边界

示例：在提出 AXI 端口时先确定是地址访问还是无地址流。这一步选择具体定义，不生成一个名为 AXI 的通用端口。

## 位宽与参数

先选存储器映射、Lite 或 Stream，再确定宽度。例如 32 位 AXI4-Lite 选通 4 位，64 位 AXI-Stream 若启用 TKEEP 则为 8 位；Stream 无地址端口。不能用一个 AXI 总宽度代表所有通道。

## 端口与采样

<div align="center">

| 候选接口或规范信号 | 通道与传输类型 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| 写地址/数据/响应和读地址/数据 | 五个独立通道 | 选 AXI3/4/5 或 Lite，各通道 VALID/READY 高时在 ACLK 沿接受。 |
| TVALID/TREADY/TDATA | 单方向流及反向就绪 | 选 AXI-Stream；不把 TLAST 解释为写响应。 |

</div>

## 功能实现

先确定 manager/subordinate 或 stream source/sink，再记录版本、宽度、ID、突发及可选信号。

## 输入组合与预期效果

- 配置口仅需单寄存器访问时选 AXI4-Lite；DMA 输出无地址的数据包时另设 AXI-Stream。两端的完成事件分别定义。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
