# HBM 接口设计

## 模块边界

示例 hbm_axi_client 是 FPGA 逻辑侧 AXI 发起端；封装内 DRAM 互连不是用户可分配的板级 GPIO。

## 位宽与参数

本例每个 AXI 口 256 位、32 位 WSTRB，即每接受拍 32 字节；地址与 ID 宽按具体硬核选择。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_hbm_awaddr / o_hbm_awvalid / i_hbm_awready | 出/出/入，地址宽/1/1 位 | 上升沿双高接受写地址。 |
| o_hbm_wdata / o_hbm_wstrb / o_hbm_wlast | 输出，256/32/1 位 | 随写数据握手推进。 |

</div>

## 功能实现

确认地址到 pseudo-channel 的划分、AXI 互连路由和 outstanding 上限。逻辑地址连续不意味着总带宽可同时取得。

## 输入组合与预期效果

- 两个逻辑端口写不同映射区并交叉读回；将两路映到同一通道与不同通道分别测吞吐。

参考：[AMD HBM 拓扑](https://docs.amd.com/r/en-US/pg276-axi-hbm/HBM-Topology)。
