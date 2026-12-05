# PF_DDR4：从控制器初始化到首笔读回

**适用目标**　microsemi / PolarFire / ddr。DDR3/4 由 PF_DDR3/PF_DDR4 配置并导出训练接口，核对 bank、lane 与用户时钟。

PolarFire fabric DDR4 子系统。MSS DDR 是另一条集成路径。以本例上层只发一笔在途访问为前提，等待控制器真正完成训练，再在实际用户接口域放行。

## 用途

在 PolarFire DDR4 控制器完成初始化后才向用户端口发起访问。本页的请求门控适合需要在重启、训练或端口反压期间暂停业务请求的设计。

## 端口与参数

| 控制或数据 | 方向 | 采样与作用 |
|---|---|---|
| CTRLR_READY | 控制器输出 | 训练和初始化成功的条件；跨入客户时钟域要按生成核时序判断是否需同步 |
| CTRLR_INIT | 控制输入 | 低到高触发重新初始化；避免重复产生边沿 |
| DQ、DQS | 物理双向 | 按生成核的颗粒、byte lane、bank 和拓扑接引脚 |
| 用户命令/返回 | 按所选 native 或 AXI 配置 | 使用本次导出 wrapper 的接受条件，按 valid 对读数据计数 |

## 接线与时序

训练包含参考时钟、PHY、DRAM 模式寄存器以及读写校准。将 CTRLR_READY 作为就绪条件，初始化时间由生成的控制器处理。重新训练前先冻结新事务并排空或明确作废未完成请求。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: PF_DDR4
// Module Name: pf_ddr4_example
// Description: Demonstrates memory-controller transactions.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: PF_DDR4.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: PF_DDR4
// 模块名称: pf_ddr4_example
// 模块说明: 在 PolarFire DDR4 控制器完成初始化后才向用户端口发起访问。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: PF_DDR4.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module pf_ddr4_example
(
	//--------------存储控制器接口--------------//
	input wire i_ctrl_ready_user,               // 控制器用户侧就绪
	input wire i_restart_pending,               // 通路恢复后需要重新启动
	input wire i_port_ready,                    // 用户端口可提交请求
	input wire i_req_valid,                     // 当前请求有效
	output wire o_req_ready,                    // 请求接收端就绪
	output wire o_req_fire                      // 当前请求握手成功
);

	//---------------输出信号连线---------------//
	// 用户包装；i_ctrl_ready_user 是用户时钟域安全的就绪信号。
	assign o_req_ready = i_ctrl_ready_user && !i_restart_pending && i_port_ready;
	assign o_req_fire = i_req_valid && o_req_ready;
endmodule
```

## 输入与预期

![本例时序](pf_ddr4-timing.svg)

[WaveDrom 源文件](pf_ddr4-timing.json)

控制器就绪且无重启请求时，应用请求仍须等待端口就绪。

复位后在 READY=0 时持续给 req_valid，不应产生 req_fire；首次就绪且 port_ready 后只接收一次。先向两个地址写不同图样，随后读回。主动重新初始化，不能假定旧 DRAM 内容或在途返回仍有效。READY 长期不来时，在 SmartDebug DDR Debug 分辨训练停在哪个阶段。

[Microchip Fabric DDR4 初始化及 CTRLR_READY](https://www.microchip.com/content/dam/mchp/documents/FPGA/ProductDocuments/UserGuides/PolarFire_FPGA_PolarFire_SoC_FPGA_Memory_Controller_User_Guide_VB.pdf#page=43) · [PF_DDR4 生成工程](https://github.com/microchip-fpga-solutions/mpfs250-video-kit-drm/releases)

### 本系列依据

- [PolarFire / PolarFire SoC Macro Library](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf)
- [PolarFire 控制器与 XCVR 发布资料](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/core-docs/Libero/pf_launch/Tool/libero_soc_polarfire_release_notes.pdf)
