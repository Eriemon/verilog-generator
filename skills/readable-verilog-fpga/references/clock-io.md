# 时钟、复位和 I/O

| 场景 | 选型和连接 | 验证场景 |
|---|---|---|
| 全局时钟、时钟切换与门控 | 普通停顿先用寄存器 CE。确需控制时钟树时选择该族专用 buffer/mux，核对使能采样及无毛刺切换条件。 | 切换前后观测末个和首个有效边沿，检查最小脉宽和时钟约束。 |
| PLL、MMCM 与复位 | 给出输入频率、输出频率/相位、合法 VCO 范围和反馈方式。确定失锁动作与各域复位释放时刻。 | 输入未稳定、锁定、失锁、重新锁定分别驱动；功能模型的 lock 延迟按其文档解释。 |
| 单端、差分、双向 I/O | 核对 bank 电压、I/O 标准、封装管脚和终端；双向场景写明数据、回读、三态使能及其极性。 | 停止驱动后对端接管，验证换向周期与输出高阻。 |
| 源同步 DDR、SERDES 和输入延迟 | 核对转发时钟、数据边沿、串化比、位序、延迟校准和复位；在板级约束记录输入/输出延迟。 | 连续两个不对称字，检查两个边沿的顺序、首位相位及复位后的首个完整字。 |

例如，同一 DDR 转发时钟需求在 7 Series 可查 ODDR，在 UltraScale 可查 ODDRE1。先取该系列模板，核对数据对和复位的采样方式，再写 wrapper。[7 Series ODDR](https://docs.amd.com/r/2024.1-English/ug953-vivado-7series-libraries/ODDR) · [UltraScale ODDRE1](https://docs.amd.com/r/2024.1-English/ug974-vivado-ultrascale-libraries/ODDRE1)

7 Series 功能仿真例：ODDR 的 DDR_CLK_EDGE 设为 OPPOSITE_EDGE，CE=1、R=S=0。等待 glbl.GSR 释放，在一周期内给 D1/D2=1/0，下一周期给 0/1。分别在上升沿、下降沿后采样，Q 的四个观测值应为 1、0、0、1。在 Vivado 2024.1 的 Verilog 功能库中，顶层仿真同时纳入 unisims/ODDR.v 与 glbl.v。
