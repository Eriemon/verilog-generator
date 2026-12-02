# 器件族和库的选择

| 工程目标 | 从哪里取得正式声明 | 容易误用的地方 |
|---|---|---|
| AMD 7 Series / Zynq-7000 | Vivado 对应版本的 Libraries Guide 和该 primitive 的语言模板 | ODDR、RAMB36E1、DSP48E1 分属 I/O、存储、计算，分别核对端口及模式。[UG953](https://docs.amd.com/r/2024.1-English/ug953-vivado-7series-libraries) |
| AMD UltraScale / UltraScale+ | 匹配 part 的 UG974 条目及本机 UNISIM 模型 | ODDRE1 的正式端口与时钟语义和 7 Series ODDR 有区别，迁移时逐项复核。[UG974 ODDRE1](https://docs.amd.com/r/2024.1-English/ug974-vivado-ultrascale-libraries/ODDRE1) |
| AMD Versal | 按具体系列和工具版本查 Libraries Guide | 例如 AI Core 的 RAMB36E5 有自身的宽深组合、写使能和读模式。[UG1353 RAMB36E5](https://docs.amd.com/r/2024.1-English/ug1353-versal-architecture-ai-libraries/RAMB36E5) |
| Altera / Intel FPGA | Quartus 选定 family 后查推断模板、IP 参数和对应 family 的仿真库 | 区分底层 ATOM、可参数化宏和 IP；按仿真器与器件选择库。[Quartus 仿真库](https://docs.altera.com/r/docs/683080/23.1/intel-quartus-prime-standard-edition-user-guide-third-party-simulation/the-intel-quartus-prime-simulation-library) |
| Lattice | 按 family 选库，例如 ECP5 的 sysIO、sysCLOCK、memory、sysDSP、SERDES 指南 | 相同功能在 iCE40 与 ECP5 要分别核对名称、模式与资源。[ECP5 文档目录](https://www.latticesemi.com/Products/FPGAandCPLD/ECP5) |
| Microchip | 选定器件后查 Libero 的对应 Macro Library | PolarFire 的 RAM1K20 有单独的同步读写、宽深和 ECC 配置。[PolarFire Macro Library](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf#page=54) |

其他系列按相同步骤从对应厂商库和工具模板核查。工具能找到某一模型，只能说明模型可用；还要从目标器件资源表和实现结果核对该 part 是否支持选定配置。
