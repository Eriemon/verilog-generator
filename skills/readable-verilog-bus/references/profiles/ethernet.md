# 以太网介质侧与管理接口
先指定 MAC 侧或 PHY 侧、速率和器件端口形态，分别记录 TX/RX 时钟来源及约束。明确前导码、FCS、IFG 的负责层。[AMD GMII](https://docs.amd.com/r/en-US/pg138-axi-ethernet/Ethernet-GMII-Interface) · [AMD RGMII](https://docs.amd.com/r/en-US/pg138-axi-ethernet/Ethernet-RGMII-Interface) · [AMD XGMII](https://docs.amd.com/r/en-US/pg210-25g-ethernet/XGMII-25GMII-Interface-Ports)

## MII
10/100 Mbit/s 常用四位 SDR 数据；区分 TX_CLK/RX_CLK、TX_EN/RX_DV、ER，半双工另查 CRS/COL。验收：用两个不同半字节核对同一字节的先后顺序，核对帧尾有效撤销与错误上报。

详细设计：[MII](ethernet/mii.md)

## RMII
共用参考时钟的两位数据接口；按 PHY 手册确认 REF_CLK 来源、CRS_DV 解释与低速重复规则。验收：连续帧和空闲切换、10/100 模式分别检查每次有效数据采样。

详细设计：[RMII](ethernet/rmii.md)

## GMII
千兆模式每个有效节拍传一个八位字节，分别标记 TXD/TX_EN/TX_ER 与 RXD/RX_DV/RX_ER；TX/RX 可处于不同域。低速兼容模式需按目标 MAC 的 MII 接口约定。
验收：有效期内连续变化的字节、末字节与错误指示同拍；跨到系统时钟侧时检查帧边界不会错配。

详细设计：[GMII](ethernet/gmii.md)

## RGMII; RGMII-ID
千兆模式四位 DDR，上升沿承载低半字节、下降沿承载高半字节；TX_CTL 分别编码 EN 和 EN XOR ER，RX_CTL 对应 DV 和 DV XOR ER。低速模式单独确认半字节与控制重复规则。确认 RX/TX 两个方向分别由 PHY、FPGA 或 PCB 提供时钟偏移，避免重复加延迟。
验收：以 0xA5 观察上升沿 5、下降沿 A；EN=1、ER=1 时两个控制采样值为 1、0。检查 I/O 原语、输入/输出延时约束及速率切换。

详细设计：[RGMII](ethernet/rgmii.md) · [RGMII-ID](ethernet/rgmii-id.md)

## XGMII
按端口区分标准 32 位 DDR/4 个控制位与常见 IP 64 位 SDR/8 个控制位；每个字节 lane 配一个控制位。确认 lane 排序、允许的 START 位置、终止和空闲字符以及本端错误指示。
验收：相同字节值在控制位 0/1 下分别作为数据/控制解释；在允许的不同 lane 终止，核对尾部字节和随后的 IDLE。不要把 MAC–PCS 字符接口与串行 GT 引脚混为同一层。

详细设计：[XGMII](ethernet/xgmii.md)

## SGMII
确认串行收发器、PCS、MAC 数据侧的分界、线速、时钟恢复、带内状态和协商模式；按具体 PCS 说明区别于 1000BASE-X。验收：链路建立、丢锁、重新协商和 10/100/1000 速率变化后的数据交付。

详细设计：[SGMII](ethernet/sgmii.md)

## MDIO | MDC/MDIO
确认 Clause 22 或 Clause 45、PHY 地址、寄存器或设备地址、前导码及 turnaround。读操作在规定时刻释放 MDIO，分开建模 MDC、输出数据、驱动使能和回读。
验收：已知 ID 寄存器读、目标不存在、连续地址/数据操作及共享线上驱动交接。

详细设计：[MDIO](ethernet/mdio.md)

## XAUI
10G XGMII 扩展的四条串行 lane，分别检查收发和去偏斜。

详细设计：[XAUI](ethernet/xaui.md)

## XLAUI
40G 的四 lane 电气 attachment interface。

详细设计：[XLAUI](ethernet/xlaui.md)

## CAUI
100G 电气接入接口需要先确定 CAUI-10 或 CAUI-4。

详细设计：[CAUI](ethernet/caui.md)

## CAUI-10
100G 十条 10G 级电气 lane。

详细设计：[CAUI-10](ethernet/caui-10.md)

## CAUI-4
100G 四条 25G 级电气 lane。

详细设计：[CAUI-4](ethernet/caui-4.md)
