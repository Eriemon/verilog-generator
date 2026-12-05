# eDP 接口设计

## 模块边界

示例 `edp_panel_sequencer` 控制内置面板的电源、链路与背光。明确 Source、面板 TCON、主链路和 AUX 的分界，HPD 是否可用按面板接线确认。

## 位宽与参数

电源使能、训练状态和背光使能各 1 位。本例像素 RGB、每分量 8 位、1 PPC=24 位；Main Link lane 数、速率、背光 PWM 频率及定时器位宽按面板规格选。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_edp_panel_power_en / o_edp_backlight_en | 输出，各 1 位 | 本例高有效；若板级反相在包装层映射。 |
| i_edp_clk / i_edp_link_ready / i_edp_video_stable | 输入，各 1 位 | 控制域上升沿检查已同步状态，高表示本阶段满足。 |
| o_edp_backlight_pwm | 输出，1 位 | 本例占空比调光；使用 AUX 调光的面板改走对应寄存器。 |

</div>

## 板级面板发送端口（eDP Source）

本例面板连接器布两条 Main Link lane，并引出 AUX、HPD 和独立背光控制；引脚表与面板时序图决定实际取舍。Main Link 由 Source 发往面板，接收端恢复时钟。示例的差分参考时钟来自本板时钟源，只进入 FPGA PHY。

```verilog
module edp_panel_phy_top #(
	//----------------可覆盖参数----------------//
	parameter integer C_EDP_LANES = 2           // eDP 主链路的数据通道数
)
(
	//---------------板上参考时钟---------------//
	input wire i_edp_refclk_p,                  // 差分参考时钟输入正端
	input wire i_edp_refclk_n,                  // 差分参考时钟输入负端

	//--------------主链路差分输出--------------//
	output wire [C_EDP_LANES-1:0] o_edp_tx_p,   // 主链路差分发送通道正端
	output wire [C_EDP_LANES-1:0] o_edp_tx_n,   // 主链路差分发送通道负端

	//----------------AUX双向通道---------------//
	inout wire io_edp_aux_p,                    // AUX 双向差分通道正端
	inout wire io_edp_aux_n,                    // AUX 双向差分通道负端

	//---------------板级控制接口---------------//
	input wire i_edp_hpd,                       // 显示接收端热插拔检测
	output wire o_edp_panel_power_en,           // 面板电源使能
	output wire o_edp_backlight_en,             // 面板背光使能
	output wire o_edp_backlight_pwm             // 背光亮度调制
);
```

P/N 各 2 位表示两对高速数据，AUX 为一对双向差分线。可选 1/2/4 lane 时同时确认面板、连接器布线与 IP 配置。电源使能接板级电源开关；背光 EN/PWM 的有效极性和顺序取自面板。未引出 HPD 或使用 AUX 调光的面板，应删除相应示例管脚，记录真实的可访问条件与调光通路。面板像素时钟、训练成功和视频稳定是用户侧状态；引脚仿真之外，链路质量和上电时序需实测。[VESA eDP 面板与 AUX 边界](https://www.vesa.org/wp-content/uploads/2010/12/DisplayPort-DevCon-Presentation-eDP-Dec-2010-v3.pdf)

## 功能实现

依据面板时序依次供电、等待 AUX 可访问、读取 DPCD、训练、启动合规视频，再开背光。掉电、最短重启间隔与训练失败的回退顺序单列；PSR/DSC 按端点能力选择。

## 输入组合与预期效果

- 电源有效但 link_ready=0：背光保持关闭。
- 链路就绪、有效视频已稳定且面板等待时间届满：再拉高背光；关屏时按面板定义的反向时序测量。

参考：[VESA eDP 面板架构](https://www.vesa.org/wp-content/uploads/2010/12/DisplayPort-DevCon-Presentation-eDP-Dec-2010-v3.pdf)。
