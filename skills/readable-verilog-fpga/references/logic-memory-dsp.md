# 逻辑、存储和计算

| 资源 | 写 spec 前要确定 | 选型与核对 |
|---|---|---|
| LUT、FF、进位链、移位寄存器 | 时钟使能、复位覆盖哪些位、可接受延迟 | 从可推断 RTL 开始。确需指定物理结构时核对 LUT INIT 的输入位序、进位起点、级联和放置。 |
| 分布式 RAM、块 RAM、大容量片上 RAM | 端口数、宽深、读出拍数、字节使能、双时钟及同址访问 | 按族查可用模式及读写冲突表。给定旧值 A，同时写 B 并读同址，分别约定返回 A、B、保持或未定义。未定义值无需进入 golden。 |
| FIFO | 时钟关系、满空、首字直通、复位完成、可计数容量 | 选择可推断结构、宏或生成 IP；独立时钟下核对满空标志跨域延迟。 |
| DSP/乘加器 | 输入符号、乘积及累加宽度、舍入、饱和、流水使能和清零 | 先核对推断后的 DSP 与寄存器分布。只有明确需要硬块模式或专用级联时才绑定 primitive；用连续运算及插入 CE 停顿检查数据与有效位同时推进。 |

把目标资源数和实际综合网表的映射分别记录。若复位或异步读使 RAM/移位寄存器变为大量 FF，应先复核行为能否改变，再调整推断模板。[7 Series 库指南](https://docs.amd.com/r/2024.1-English/ug953-vivado-7series-libraries) · [PolarFire RAM1K20](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf#page=54)
