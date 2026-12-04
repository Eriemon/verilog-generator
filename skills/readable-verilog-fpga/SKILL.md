---
name: readable-verilog-fpga
description: Select FPGA device resources for a specified part or family. Use when choosing inference, a vendor primitive, or generated IP, or when checking primitive ports, simulation libraries, constraints, and resource mapping.
---

# FPGA 器件与原语

## 厂商手册索引

已知厂商时，打开对应的 Markdown 手册，再按器件系列选择原语类别。命令行查询使用表中的 `--vendor` 标识。

| 厂商 | `--vendor` | 厂商手册 | 器件系列举例 |
|---|---|---|---|
| AMD / Xilinx（赛灵思） | `xilinx` | [Xilinx 器件系列](references/xilinx/README.md) | Artix-7、Kintex UltraScale+、Versal AI Core |
| Altera / Intel FPGA（阿尔特拉） | `altera` | [Altera 器件系列](references/altera/README.md) | Cyclone V、MAX 10、Agilex 7 |
| Pango Micro（紫光同创） | `pangomicro` | [Pango 器件系列](references/pangomicro/README.md) | Logos、Logos2、Titan2 |
| Anlogic（安路科技） | `anlogic` | [Anlogic 器件系列](references/anlogic/README.md) | SALEAGLE EG4、SALPHOENIX PH1A |
| Gowin（高云） | `gowin` | [Gowin 器件系列](references/gowin/README.md) | GW1N、GW2A、GW5A |
| Hercules Microelectronics（京微齐力） | `hercules` | [Hercules 器件系列](references/hercules/README.md) | HME-H7、HME-P1 |
| Elitestek / Efinix（易灵思） | `elitestek` | [Elitestek 器件系列](references/elitestek/README.md) | Trion、Titanium |
| EHiway（中科亿海微） | `ehiway` | [EHiway 器件系列](references/ehiway/README.md) | EQ6HL45、EQ6GL9、EQ6HL9 |
| Lattice（莱迪思） | `lattice` | [Lattice 器件系列](references/lattice/README.md) | iCE40 UltraPlus、ECP5U、ECP5UM5G |
| Microsemi / Microchip（美高森美 / 微芯） | `microsemi` | [Microsemi 器件系列](references/microsemi/README.md) | PolarFire、SmartFusion2、IGLOO2 |

## 原语的用途

原语用于从 RTL 直接调用器件提供的硬件单元。当设计依赖特定的读写行为、时钟路径、管脚电气功能或专用运算资源时，按它在模块中承担的工作选型。

| 模块需要完成的工作 | 对应资源与用途 |
|---|---|
| 保存或传递数据 | 按地址查表或更新缓存选 RAM/ROM；按写入顺序交付数据选 FIFO。独立读写时钟之间传输连续数据流选双钟 FIFO。 |
| 计算或译码 | LUT 实现固定组合函数，进位链传播逐位进位，DSP 承担乘法或乘加；按精度和允许的流水延迟选择配置。 |
| 生成、分配时钟或跨域 | PLL 从参考钟产生工作时钟，专用时钟缓冲负责分配或门控。跨域时，稳定单比特电平、事件脉冲和多位控制字分别选择电平同步、脉冲同步或握手。 |
| 连接外部器件 | I/O 缓冲完成输入、驱动和释放；DDIO 在两个边沿传送数据；SERDES 在位流与并行字之间转换。需要从高速串行数据恢复时钟时查询硬收发器。 |
| 读取系统信息 | 温度监测选片上 ADC，板卡追踪读取器件唯一 ID，识别当前加载的设计则读取比特流构建标识。 |

每篇资源手册在参数和例化前给出 `## 用途`，说明**该资源完成什么硬件功能、什么设计需求会选它**。影响选择时写明访问方式、时钟关系或可见延迟。生成 IP、推断 RTL 和接口包装分别说明其实际职责。向下游交接选型时，用一句话把具体原语与当前模块的需求对应起来。

## 选择资源

1. 读取 spec 顶层 `implementation_target` 和已有工程的实际 part，有冲突时与用户确认。计数、状态机、流水及可推断 RAM 优先用通用 RTL。
2. 需要差分 I/O、专用时钟、固定硬块或精确器件行为时，确认厂商、器件族、完整料号及工具版本。只查本次资源对应的库声明、合法参数、使用条件和仿真模型。

3. 从[厂商与系列索引](references/device-families.md)选择目标，或用 `fpga --part <料号>` 读取该系列实际收录的类别。再用 `--resource` 获取对应手册正文。原语的主目录是 `references/<厂商>/<系列>/<资源类别>/`。CDC 可引用双钟 FIFO，I/O 可引用双沿寄存器；同一实例只维护一份。

存储分别查块 RAM（`ram` / `BRAM`）、分布式 RAM（`lutram`）、逻辑 ROM、UltraPlus 的 `spram`、UltraScale+ 的 `uram` 和 PolarFire 的 `microsram`。外部 DDR 控制器查 `ddr`，双沿 I/O 查 `ddio`，引脚延迟查 `iodelay`。源同步串并转换查 `serdes`，带 CDR 的硬收发器或 GT 专用参考钟查 `transceiver`。按系列还可查 `dsp`、`carry`、`srl`、`register`、`analog`、`oscillator`、`configuration`、`deviceid`。Vivado 系列的 `xpm` 汇总已收录的 XPM 宏。返回 `resource_not_catalogued` 时，应按该器件手册核实硬件能力。

```sh
python -m verilog_generator fpga --vendor pangomicro --part PG2L100H --resource fifo
```

省略参数列厂商，仅给厂商列系列；可用 `--family` 选择系列，或直接传 `--part` 匹配已收录的料号前缀。系列与料号同时提供时必须相容。返回候选或未匹配时，按工程 part 和厂商手册补足；型号前缀只用于导航，器件密度、速度级、bank、封装和已生成 IP 仍决定可用资源。

## 原语怎么用

- [Logos 的 GTP_FIFO18K](references/pangomicro/logos/fifo/GTP_FIFO18K.md) 演示普通双时钟 FIFO，显式绑定包控制脚；[Logos 接收解串](references/pangomicro/logos/serdes/GTP_ISERDES.md)与[发送串化](references/pangomicro/logos/serdes/GTP_OSERDES.md)按同一字钟和位序验收。
- [Artix-7 LUT6_2](references/xilinx/artix-7/lut/LUT6_2.md) 展开双输出共享 INIT 的关系；[XPM_CDC_HANDSHAKE](references/xilinx/artix-7/cdc/XPM_CDC_HANDSHAKE.md) 说明多位控制字的四相交付。[资源覆盖与证据边界](references/resource-coverage.md)列出仍须按本机库确认的类别。

- [Xilinx → Artix-7 → BRAM → RAMB18E1](references/xilinx/artix-7/bram/RAMB18E1.md) 给出 1024×18 的实例、逐端口的地址与字节使能说明及读旧值波形。
- [Pango → Logos2 → FIFO → GTP_FIFO18K_E1](references/pangomicro/logos2/fifo/GTP_FIFO18K_E1.md) 给出空满参数和使能接法，按不同比率的两个时钟写 A5、3C 后独立读回。
- [Hercules → HME-H7 → FIFO](references/hercules/hme-h7/fifo/HME_FIFO.md) 核对配置器实际生成的复位、空满和读确认端口；[EHiway → EQ6HL45 → BRAM](references/ehiway/eq6hl45/bram/BRAM-read-first.md) 给出可仿真的读旧值与字节写入实现。

每个资源详页直接给出从 `module` 到 `endmodule` 的完整示例。原语示例声明全部用户信号，展开地址与 lane 适配，连接当前模式所需的时钟、复位和静态输入。每个具名参数独占一行并解释取值。每个具名端口独占一行并注明原语端口的实际位宽、用途及常量或悬空的理由。配置器 IP 标明生成实体名和所选配置；用户侧协议示例标明接口边界。

时序以同目录 WaveJSON 为源，使用 WaveDrom 渲染 SVG，正文链接两者。注明采样沿、数据有效时刻及跨时钟等待。引用原厂 PDF 的波形时标明手册、图号和对应工作模式。按例子设计的激励标为本例时序。可用 `wavedrom --input <波形>.json` 将 SVG 输出到标准输出。

| 资源 | 需要作出的决定 |
|---|---|
| [时钟、复位、I/O、串并转换](references/clock-io.md) | 专用时钟网络、bank、差分方向、DDR 采样边沿 |
| [逻辑、存储与运算](references/logic-memory-dsp.md) | 推断方式、读写冲突、流水延迟、字节使能及资源映射 |
| [收发器、硬核与器件配置](references/hard-ip.md) | 原语、厂商宏或生成 IP 的边界、启动条件和模型 |

## 实现与验收

- 在模块 `implementation` 中记录资源选择、理由、时钟、复位、延迟及替代方案的行为差异。实例保留库中 formal 原名，包装层按功能命名；生成 IP 的端口由[总线](../readable-verilog-bus/SKILL.md)用 `bus-ports` 核对。
- spec 与模型共用外部行为约定；golden 独立于厂商模型。缺库时记录库名、版本及受阻步骤，空 stub 仅用于核对接口。
- 资源选择影响可见延迟或复位时交[规格](../readable-verilog-spec/SKILL.md)确认；绑定已定时把库声明、参数和约束交[生成](../readable-verilog-generate/SKILL.md)，库模型与测试条件交[验证](../readable-verilog-verify/SKILL.md)。
- 交付中分别给出实际仿真模型与功能覆盖、综合网表资源映射、实现后的时钟和 I/O 约束结果。
