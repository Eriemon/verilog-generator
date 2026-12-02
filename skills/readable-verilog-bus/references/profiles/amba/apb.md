# APB 接口设计

## 模块边界

示例 `apb_reg_bank` 为寄存器 completer。以具有 PREADY 的版本说明等待；固定两拍设备见 [APB2](apb2.md)。

## 位宽与参数

本例 PADDR 取 `C_ADDR_WIDTH=16` 位（项目可选 16/32），PWDATA/PRDATA 取 `C_DATA_WIDTH=32` 位。按选定 APB 版次确定可用宽度；若有 PSTRB 则每 8 位数据对应 1 位选通。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_apb_pclk / i_apb_preset_n | 输入，各 1 位 | 上升沿采样；复位低有效，释放约束按集成规格。 |
| i_apb_psel / i_apb_penable / i_apb_pwrite | 输入，各 1 位 | 选择、访问使能高有效；写=1，读=0。 |
| i_apb_paddr / i_apb_pwdata / o_apb_prdata | 入/入/出，`C_ADDR_WIDTH` / `C_DATA_WIDTH` / `C_DATA_WIDTH` 位 | 宽度按配置，写入或读出选中寄存器。 |
| o_apb_pready / o_apb_pslverr | 输出，各 1 位 | 支持时 ready 高完成 ACCESS，错误响应在完成拍解释。 |

</div>

## 功能实现

SETUP 译码，ACCESS 完成时才产生一次写使能。

## 输入组合与预期效果

- 写地址 4、数据 0x21：SETUP 时 PENABLE=0，ACCESS 时 PREADY=0 仍保持请求，PREADY=1 的沿才写入。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
