# APB5 接口设计

## 模块边界

示例 `apb5_peripheral` 接入 APB5 互连。基本访问沿用 [APB4](apb4.md)。按规范版次与对端约定 wakeup、用户及检查信号是否存在。

## 位宽与参数

本例配置 PADDR 32 位、PWDATA/PRDATA 32 位、PSTRB 4 位、PWAKEUP 1 位。选用用户或校验边带时，从实际 APB5 参数表逐端口列出宽度；没有启用的字段不声明零宽端口。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_apb_pwakeup | 可选输入，1 位 | 高表示 requester 有活动需求；与访问完成分别判定。 |
| i_apb_psel / i_apb_penable / o_apb_pready | 入/入/出，各 1 位 | 选中访问且就绪时提交。 |

</div>

## 功能实现

若外设域可休眠，明确唤醒同步与逻辑就绪时机；列出项目真正启用的边带。

## 输入组合与预期效果

- 只有 PWAKEUP 升高时寄存器无写动作；随后实际写访问完成的沿才改变寄存值。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
