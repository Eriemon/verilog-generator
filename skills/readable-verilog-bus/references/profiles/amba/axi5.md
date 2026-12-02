# AXI5 接口设计

## 模块边界

示例 `axi5_atomic_target` 为支持指定原子操作的存储器端。普通读写参见 [AXI4](axi4.md)，按实际 Issue 及能力声明补充可选通道字段。

## 位宽与参数

本例选定 `C_DATA_WIDTH=64`、`C_ADDR_WIDTH=48`，WSTRB=8 位，使用时 AWATOP 固定 6 位。数据通路如配置为 128 位，WSTRB=16；按所选原子操作再核实访问尺寸、响应数据宽度和对齐限制。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_axi_awatop | 可选输入，6 位 | 写地址相位上的原子操作编码，零表示普通写。 |
| i_axi_awvalid / o_axi_awready / i_axi_wdata | 入/出/入，1/1/`C_DATA_WIDTH` 位 | 地址与操作数分别接受。 |
| o_axi_bvalid / o_axi_rvalid | 输出，各 1 位 | 应答及是否返回旧值由事务类型决定，各自受对应 READY 控制。 |

</div>

## 功能实现

针对实际支持的原子操作建立不可分割的读改写及返回顺序；不支持时在集成阶段明确能力。

## 输入组合与预期效果

- 若支持带返回值的 AtomicLoad ADD，原值 5、操作数 3 时存储结果为 8，要求返回的旧值为 5；分别停顿 R、B 通道核对保持。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
