# AMBA 接口设计

## 模块边界

选型示例：为处理器配置寄存器和 DMA 数据通路分别指定端点。AMBA 是规范族，先确定访问模型再定模块端口。

## 位宽与参数

AMBA 族名不决定端口宽度。例：同一工程的 APB 寄存器口可为 32 位，AXI-Stream 数据口可为 64 位；两者各自确认地址、数据、掩码与 ID 参数。两条接口应分别列入本次模块合同。

## 端口与采样

<div align="center">

| 候选接口或规范信号 | 通道与传输类型 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| 配置访问 | 按对端选 APB 或 AXI4-Lite | 前者有 SETUP/ACCESS，后者读写分离且 AW/W 独立。 |
| 地址化批量读写 | 按对端选 AHB 或 AXI | 定义地址、返回、突发与排序。 |
| 有序流/一致性 | 按需选 AXI-Stream/CHI 等 | 前者以拍为单位，后者须明确节点角色及事务类型。 |

</div>

## 功能实现

将不同功能写成独立 bus_interfaces 条目，记录版本、时钟和方向；按叶协议确定电平和端口名。

## 输入组合与预期效果

- 同一模块含 APB 配置口和流输出：APB 写完成只表示配置被接受，流数据另以 TVALID/TREADY 判断。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
