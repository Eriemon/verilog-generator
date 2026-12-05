# DisplayPort 接口设计

## 模块边界

示例 `dp_source_adapter` 连接 DP TX 子系统，FPGA 侧为 Source。像素入口、AUX 控制、HPD 和 Main Link 是四个不同的边界。

## 位宽与参数

传统 DP 示例选 1/2/4 条 main lane 之一；例选四条不等于四个像素/拍。RGB888×2 像素侧 48 位。链路速率、编码、色深、MST/DSC、可用带宽与对端及 IP 版本一同确认。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_dp_pixel_clk / i_dp_de / i_dp_rgb | 输入 1/1/3×BPC×PPC 位 | 像素域上升沿，DE 高消费像素组。 |
| i_dp_hpd / i_dp_training_done | 输入，各 1 位 | HPD 指示连接或中断；training_done 是本例控制器状态，高表示训练已成功。 |
| o_dp_main_stream_enable | 输出，1 位 | 本地控制，以选定视频与链路配置启用传输。 |

</div>

## 板级发送端口（DP Source）

以下为 FPGA 内置 DP TX PHY 的物理侧声明；前表的像素入口及训练状态位于核的用户侧。此板给 GT 提供一对差分参考时钟。Main Link 的时钟由接收端从串行数据恢复，连接器侧没有 HDMI TMDS 那样的独立时钟对。

```verilog
module dp_source_phy_top #(
	//----------------可覆盖参数----------------//
	parameter integer C_DP_LANES = 4            // DisplayPort 主链路的数据通道数
)
(
	//---------------板上参考时钟---------------//
	input wire i_dp_refclk_p,                   // 差分参考时钟输入正端
	input wire i_dp_refclk_n,                   // 差分参考时钟输入负端

	//--------------主链路差分输出--------------//
	output wire [C_DP_LANES-1:0] o_dp_tx_p,     // 主链路差分发送通道正端
	output wire [C_DP_LANES-1:0] o_dp_tx_n,     // 主链路差分发送通道负端

	//----------------AUX双向通道---------------//
	inout wire io_dp_aux_p,                     // AUX 双向差分通道正端
	inout wire io_dp_aux_n,                     // AUX 双向差分通道负端

	//---------------板级控制接口---------------//
	input wire i_dp_hpd                         // 显示接收端热插拔检测
);
```

P/N 各为 4 位表示四对发送线；例支持 1/2/4 条布线，协商启用的 lane 数不能超过实际走线及 IP 能力。AUX 为一对半双工差分线，注意请求发送、释放和接收回复的周转；HPD 由 Sink 指向 Source。若板上有外置 AUX 收发器，FPGA 顶层按芯片引脚列单端发送、接收、方向使能，差分 AUX 对位于收发器另一侧。EDID 经 I²C-over-AUX 获取时仍走 AUX 物理线。[AMD AUX 信号定义](https://docs.amd.com/r/en-US/pg299-v-dp-txss1/AUX-Signals)

## 功能实现

AUX 访问 DPCD/需要时读取 EDID，选择双方支持的链路参数，执行规定训练后设置主流参数。HPD IRQ 和断开应由控制端分别处理。PHY/GT 侧差分 lane 与用户并行总线独立约束。

## 输入组合与预期效果

- 4 lane 训练失败而允许降低速率时：仅在新组合带宽足够且重新训练成功后启动。
- 有效帧中链路断开：撤销允许发送状态；重新连接后按策略恢复到确定帧边界。

参考：[AMD DisplayPort TX 子系统](https://docs.amd.com/r/en-US/pg199-displayport-tx-subsystem/Introduction) · [HPD 后的流程](https://docs.amd.com/r/en-US/pg199-displayport-tx-subsystem/Upon-HPD-Assertion)。
