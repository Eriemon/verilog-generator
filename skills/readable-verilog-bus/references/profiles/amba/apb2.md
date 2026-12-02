# APB2 接口设计

## 模块边界

示例 `apb2_gpio` 为无等待的简单从端。继承 [APB](apb.md) 的地址/数据与两阶段定义，端口集合按 AMBA 2。

## 位宽与参数

示例 PWDATA/PRDATA 固定 32 位，地址由连接的 APB2 系统给定，本例 32 位。PSEL、PENABLE、PWRITE 各 1 位。不要把后续版本的字节选通端口加入 APB2 固定子集。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_apb_psel / i_apb_penable | 输入，各 1 位 | SETUP 为 1/0，ACCESS 为 1/1。 |
| i_apb_pwrite / i_apb_pwdata / o_apb_prdata | 入/入/出，1 / 32 / 32 位 | 写数据在选中 ACCESS 结束沿采入，读数据须按固定时限就绪。 |

</div>

## 功能实现

不依赖 PREADY/PSLVERR；慢操作另行缓存或通过状态寄存器轮询。

## 输入组合与预期效果

- 连续访问同一外设：即使 PSEL 保持高，第二笔前仍有 PENABLE 低的 SETUP 拍；仅计两次完成。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
