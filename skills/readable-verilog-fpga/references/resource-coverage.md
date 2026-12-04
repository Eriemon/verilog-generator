# 原语覆盖核对

每个系列的 README 是查询入口。命名原语、生成 IP、网表单元和推断示例在各自手册中说明；后两种的功能验证不能证明已映射到指定硬块。

| 核对对象 | 可以直接查到的内容 | 使用边界 |
|---|---|---|
| [Titan2 系列原语](pangomicro/titan2/README.md) | 18K/36K DRM、分布式 RAM/ROM、单端与差分 I/O、双沿寄存器、GPLL/PPLL、双级同步、LUT 与进位链、I/O SERDES FIFO 和 HSSTHP 参考钟缓冲 | 逐项对照 Titan2 综合库。PG2T390H 的 DDR4 HMIC_S 属于配置器 IP；高速通道配置需结合 HPLL 和 LANE。 |
| Pango FIFO | Logos 的 GTP_FIFO18K；Logos2、Titan2 的 GTP_FIFO18K_E1 与 GTP_FIFO36K_E1 | 首代另有包控制输入；分别核对 各系列的 `common/lib/gtp_lib.v` 与同名功能模型。 |
| Pango 源同步串并 | Logos 的 GTP_ISERDES/GTP_OSERDES；Logos2、Titan2 的 GTP_ISERDES_E2/GTP_OSERDES_E2 | 后缀以选定系列库为准。E2 的分频、移位、使能和级联端口与旧版不同；运行 E2 功能仿真还需加载 与目标仿真器匹配的器件内部模型。 |
| Xilinx 源同步串并 | Spartan-6 的 SERDES2，7 Series 的 SERDESE2，UltraScale/+ 的 SERDESE3，均有接收和发送实例 | Versal AI Core 走 Advanced I/O Wizard/XPHY；GT 收发器、CDR 与普通 I/O 解串分别选型。 |
| 其他收发接口 | GW1/GW2 已收录接口的 IDES8/OSER8、ECP5 的 IDDRX1F/ODDRX1F、Trion Interface Designer RX/TX、Cyclone IV/V 的 ALTLVDS_RX/TX | 只在具备相应 IOLOGIC 的管脚、合法钟比和器件配置下使用。GW5A 各子系列应先核对 Arora V GPIO 库；不从早期 IOLOGIC 直接外推端口。 |
| 真值表 | Xilinx LUT4/LUT6/LUT6_2、GTP_LUT4/6、Gowin LUT4、iCE40 SB_LUT4、ECP5 LUT4、EFX_LUT4，以及 Cyclone V 的普通组合 ATOM | Microsemi CFG4 按布局后宏说明；EG4 的 AL_MAP_LUT4 是开源综合映射单元。缺正式 HDL 声明的系列给出可验证的 LUT 推断路径。 |
| 算术进位 | Spartan-6/7 Series 的 CARRY4、UltraScale/+ 的 CARRY8、Titan2 的 GTP_LUT6CARRY、Trion 的 EFX_ADD、iCE40 的 SB_CARRY | EFX_ADD 同时产生和与进位；SB_CARRY 仅产生进位。 |
| DSP | 7 Series 与 UltraScale/+ 的 DSP48E1/E2、Logos2/Titan2 的 GTP_APM_E2、GW2A 的 MULT18X18、Trion 的 EFX_MULT | 按对应原语配置位宽、输入符号和寄存级；H7P20 和 EQ6HL45 条目给出乘法推断及综合资源报告检查。 |
| 时钟源与系统资源 | SmartFusion2/IGLOO2 的 RCOSC 到 fabric 通路、iCE40 UltraPlus 的 SB_HFOSC、安路 EG4 的 EG_PHY_OSC、MAX 10 的 Unique Chip ID、7 Series 的 XADC | 振荡器输出受器件频率容差约束。芯片 ID、比特流构建标识、模拟监测分别查询。 |
| XPM 宏 | 7 Series、UltraScale/+ 和 Versal AI Core 的同步/异步 FIFO、简单双口 RAM、总线握手、脉冲跨域、复位同步等 | XPM 是参数化宏；适用架构、支持模式和仿真库与底层硬原语分别核对。Spartan-6 的 ISE 流程不加载 XPM。 |

资料入口：[Pango Logos 原语库](https://pangomicro.com/en/uploads/41390768_1711095922.pdf) · [Logos2 原语库](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf) · [AMD 7 系列 XPM](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [Versal 源同步 I/O 迁移](https://docs.amd.com/r/en-US/ug1273-versal-acap-design/High-Performance-I/O)。
