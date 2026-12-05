# RAMB18E1：1024 × 18 的同步 RAM

**适用目标**　xilinx / Spartan-7 / bram。`RAMB18E1`/`RAMB36E1`；从推断模板起步，要求确定的 byte enable 或同址行为时核对 WRITE_MODE。

7 Series。下面把一个 RAMB18E1 用为 1024 个 18 位字，18 位由 16 个普通数据位和 2 个 parity 位组成。例子使用 A 口；B 口禁止访问。

## 用途

用 7 Series 的块 RAM 保存可逐字节更新的数据。需要在写入同一地址时取得旧字，例如做局部修改前的比较，可使用本例的 READ_FIRST 配置。

## 端口与参数

| formal 或参数 | 位数/设置 | 接法及含义 |
|---|---|---|
| READ_WIDTH_A、WRITE_WIDTH_A | 18 | 同一端口读写均为 18 位 |
| ADDRARDADDR | 入 14 | 字地址占 [13:4]，低 4 位接 0 |
| DIADI、DIPADIP | 入 16、2 | 两个 9 位 lane 的数据及 parity |
| DOADO、DOPADOP | 出 16、2 | 读数据和两位 parity，分别核对 |
| WEA | 入 2 | 每位更新对应的 8 位数据及 1 位 parity |
| ENARDEN、CLKARDCLK | 入，各 1 | 高使能，上升沿访问 |
| DOA_REG、WRITE_MODE_A | 0、READ_FIRST | 无额外输出寄存；同端口写入沿读出旧内容 |

## 接线与时序

地址 3 应送 14 位物理地址 0x0030。RSTRAMARSTRAM 与 RSTREGARSTREG 控制读通路；复位输出不会把每个 RAM 字清零。双端口改造要制定碰撞策略，两时钟近同时写同址没有可移植的确定结果。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: RAMB18E1
// Module Name: ramb18e1_example
// Description: Uses RAMB18E1 for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: RAMB18E1.md
// Dependencies: RAMB18E1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: RAMB18E1
// 模块名称: ramb18e1_example
// 模块说明: 用 7 Series 的块 RAM 保存可逐字节更新的数据。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: RAMB18E1.md
// 依赖文件: RAMB18E1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module ramb18e1_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLKARDCLK：A 口访问时钟，上升沿采样地址、使能与写数据

	//----------------存储器访问----------------//
	input wire i_en,                            // ENARDEN：A 口高有效访问使能；撤销时不发起读写
	input wire [9:0] i_word_addr,               // 按逻辑字寻址的地址
	input wire [1:0] i_lane_we,                 // WEA：两位高有效；每位控制一个 8 位数据 lane 及其校验位
	input wire [15:0] i_data,                   // DIADI：A 口 16 位写数据；两个字节分别受 WEA[1:0] 控制
	input wire [1:0] i_parity,                  // DIPADIP：A 口两位写校验数据，与各自字节同一沿写入
	output wire [15:0] o_data,                  // DOADO：A 口读出的 16 位普通数据
	output wire [1:0] o_parity                  // DOPADOP：A 口读出的两位校验数据，和 DOADO 同字
);

	//--------------模块实例化区域--------------//
	// A 口按字访问，禁用 B 口。
	RAMB18E1 #(
		.RAM_MODE("TDP"),                       // 参数，TDP 真双口模式，本例只启用 A 口。
		.READ_WIDTH_A(18),                      // 参数，A 口读出 18 位，由 16 位数据和 2 位校验位组成。
		.WRITE_WIDTH_A(18),                     // 参数，A 口按 18 位整字组织写入，实际写 lane 由 WEA 选择。
		.READ_WIDTH_B(0),                       // 参数，设为 0，B 口不承担读操作。
		.WRITE_WIDTH_B(0),                      // 参数，设为 0，B 口不承担写操作。
		.DOA_REG(0),                            // 参数，0 旁路额外输出寄存级，读地址仍按时钟采样。
		.WRITE_MODE_A("READ_FIRST")             // 参数，同址写入时 A 口在该写沿输出更新前的字。
	)u_mem(
		.CLKARDCLK(i_clk),                      // 1 位，A 口访问时钟，上升沿采样地址、使能与写数据。
		.ENARDEN(i_en),                         // 1 位，A 口高有效访问使能；撤销时不发起读写。
		.ADDRARDADDR({i_word_addr, 4'b0000}),   // 14 位，10 位字地址接 [13:4]；低 4 位补零，匹配 1024×18 组织。
		.WEA(i_lane_we),                        // 2 位，两位高有效；每位控制一个 8 位数据 lane 及其校验位。
		.DIADI(i_data),                         // 16 位，A 口 16 位写数据；两个字节分别受 WEA[1:0] 控制。
		.DIPADIP(i_parity),                     // 2 位，A 口两位写校验数据，与各自字节同一沿写入。
		.DOADO(o_data),                         // 16 位，A 口读出的 16 位普通数据。
		.DOPADOP(o_parity),                     // 2 位，A 口读出的两位校验数据，和 DOADO 同字。
		.REGCEAREGCE(1'b1),                     // 1 位，输出寄存器使能固定为高；本配置 DOA_REG=0。
		.RSTRAMARSTRAM(1'b0),                   // 1 位，A 口 RAM 读输出复位固定无效，保留读出通路。
		.RSTREGARSTREG(1'b0),                   // 1 位，A 口附加输出寄存器复位固定无效。
		.CLKBWRCLK(i_clk),                      // 1 位，未使用的 B 口时钟接已知时钟，访问由 ENBWREN 禁止。
		.ENBWREN(1'b0),                         // 1 位，B 口使能固定为 0，禁止访问。
		.ADDRBWRADDR(14'b0),                    // 14 位，未使用 B 口的 14 位物理地址固定为零。
		.WEBWE(4'b0),                           // 4 位，B 口所有写使能位固定为 0，保护阵列内容。
		.DIBDI(16'b0),                          // 16 位，未使用的 16 位 B 口写数据固定为零。
		.DIPBDIP(2'b0),                         // 2 位，未使用的两位 B 口写校验数据固定为零。
		.REGCEB(1'b0),                          // 1 位，B 口不更新附加输出寄存器。
		.RSTRAMB(1'b0),                         // 1 位，B 口 RAM 读输出复位固定无效。
		.RSTREGB(1'b0),                         // 1 位，B 口附加输出寄存器复位固定无效。
		.DOBDO(),                               // 16 位，B 口读数据留空，本例没有 B 口读消费者。
		.DOPBDOP()                              // 2 位，B 口读校验位留空，本例仅观察 A 口。
	);
endmodule
```

## 输入与预期

![字 3 的全字写、读回、低字节更新和最终读回](ramb18e1-read-first.svg)

横轴每格一个 A 口上升沿，输入列表示沿前值，DO 列表示沿后值。首个写沿前未预置该地址，测试忽略首拍旧值。[波形数据](ramb18e1-read-first.json)

先对字 3 用 WEA=11 写 0x1234、parity=01；下一读沿应见 0x1234/01。再用 WEA=01 写 0x00AB、parity=00；该写沿读旧值，随后读沿见 0x12AB/00。把地址切到 4 再切回，检查低位对齐没有造成别名。

[UG953 · RAMB18E1](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/RAMB18E1)

### 本系列依据

- [UG953 器件库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries)
- [MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)
