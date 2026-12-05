# 外部 DDR 接口：把 byte lane 接到控制器并验证首笔读写

**适用目标**　altera / Cyclone V / ddr。外部存储器用匹配器件的 UniPHY/EMIF 配置；SoC 型另有 HPS SDRAM 接口。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

这里的端口名是应用包装的角色名。对只有器件资源表的型号，先用目标工具为确定的颗粒、位宽和速率生成 controller/PHY，再把每一个角色绑定到真实 formal。器件只支持普通双沿 I/O 时，不能据此假定它能驱动 DDR SDRAM。

## 用途

把业务逻辑接到已配置的外部内存控制器。示例分别判定请求接受与读数据返回，用于校准完成后的首笔访问以及用户口握手检查。

## 端口与参数

| 角色 | 方向/宽度 | 连接或采样 |
|---|---|---|
| DQ、DQS_P/N | 双向 | 本例 x16、两个 x8 byte lane；每组 DQ[7:0] 配自己的一对 DQS |
| DM/DBI | 器件与模式决定 | 检查 byte mask 极性和 DBI 模式；布线和用户字节 lane 的对应关系一致 |
| CK_P/N、命令/地址 | 到颗粒 | 按生成引脚约束连接，核对 bank 电压、差分端接与板级拓扑 |
| user_clk、user_reset、cal_ok | 来自 IP | 应用在用户时钟域启动，训练完成前禁止新请求 |
| req_valid、req_ready、rd_valid | 包装侧各 1 位 | 地址/写载荷按所选用户协议握手，读返回可能在多个周期后独立到达 |

## 接线与时序

先建立 byte 地址到用户地址的换算。举例：包装若以 16 字节对齐的线性 beat 为单位，byte 地址 0x100 与 0x110 映射到相邻的 beat；若 IP 接受字节地址则保持原值。不要将这个例子的右移量用于按列地址编址的原语。校准失败要保持请求关闭并保存失败状态。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ddr-interface
// Module Name: ddr_interface_example
// Description: Demonstrates memory-controller transactions.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ddr-interface.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ddr-interface
// 模块名称: ddr_interface_example
// 模块说明: 把业务逻辑接到已配置的外部内存控制器。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ddr-interface.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module ddr_interface_example
(
	//--------------存储控制器接口--------------//
	input wire i_user_enabled,                  // 用户接口已获准工作
	input wire i_req_valid,                     // 当前请求有效
	input wire i_req_ready,                     // 请求接收端就绪

	//------------------读端口------------------//
	input wire i_rd_valid,                      // 当前读数据有效

	//--------------存储控制器接口--------------//
	output wire o_req_fire,                     // 当前请求握手成功
	output wire o_capture_read                  // 本拍捕获控制器返回的数据
);

	//---------------输出信号连线---------------//
	// 单请求包装示意。用户接口协议分离命令/数据时，分别记各自的接受事件。
	assign o_req_fire = i_user_enabled && i_req_valid && i_req_ready;
	assign o_capture_read = i_user_enabled && i_rd_valid;
endmodule
```

## 输入与预期

![本例时序](ddr-interface-timing.svg)

[WaveDrom 源文件](ddr-interface-timing.json)

用户接口可用时，读返回与请求握手分别判断。

在两个不相邻且合法的地址写不同的完整突发，等待所选控制器规定的读写顺序条件后读回。再仅开放一个 byte lane 写 0xA5，其他字节应保持原值。测连续突发时在写、读通道分别插入停顿；请求数与有效返回数应按实际接受事件匹配。板上还需记录训练状态、冷启动与温压边界。

[MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface) · [PG2L/PG2T 不同封装 DQ 分组](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf#page=23)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)
