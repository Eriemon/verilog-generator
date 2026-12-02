# 其他接口
在选定器件或 IP 的规范中核对具体 profile。[Wishbone B4](https://cdn.opencores.org/downloads/wbspec_b4.pdf) · [Intel Avalon 规范](https://www.intel.com/content/www/us/en/content-details/655048/avalon-interface-specifications.html) · [NXP I²S 规范](https://www.nxp.com/docs/en/user-manual/UM11732.pdf)

## Wishbone | Wishbone-B4
明确 Classic / pipelined、地址单位、数据粒度、SEL 字节选通和支持的 ACK/ERR/RTY。流水模式分别跟踪请求被接受和响应返回；核对 STALL。验收：请求等待、连续接受后延迟返回，以及错误终止时未完成计数。

详细设计：[Wishbone](other/wishbone.md)

## Avalon-MM
确定 agent/host、地址单位、byteenable、burstcount、waitrequestAllowance 与读响应方式。命令接受与 readdatavalid 返回分别计数，不能假定读数据与地址同拍。验收：读延迟变化、写停顿、突发中途等待。

详细设计：[Avalon-MM](other/avalon-mm.md)

## Avalon-ST
明确 readyLatency、每拍 symbol 数、SOP/EOP、empty 和可选 channel/error。按所选 ready 时序判定接受条件，核对末拍有效 symbol 数和顺序。验收：背压和短包尾拍。

详细设计：[Avalon-ST](other/avalon-st.md)

## I2S | I²S | IIS
明确 BCLK/WS/SD 方向、声道顺序、每槽位数、样本位数、MSB 与 WS 翻转的关系。标准 I²S 的 MSB 相对 WS 切换延迟一个位时钟；左对齐格式另行约定。验收：左右不相同的正负样本、槽填充和静音恢复。

详细设计：[I2S](other/i2s.md)

## CAN; CAN-FD | CAN FD
先区分控制器位流、外部收发器与物理总线。确认 Classical/FD、标识符格式、标称和数据位时序及速率切换能力。控制器级需要仲裁、位填充、CRC、ACK、错误状态与恢复；若用硬核，仅设计其用户接口。验收：两节点同时起发时的仲裁、缺 ACK、错误恢复和所选 FD 数据长度。

详细设计：[CAN](other/can.md) · [CAN-FD](other/can-fd.md)
