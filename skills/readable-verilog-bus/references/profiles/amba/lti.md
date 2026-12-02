# LTI 接口设计

## 模块边界

示例 `lti_translation_manager` 使用本地翻译服务。按 Issue 指定 VC 数量、各通道 credit 和打开/关闭状态。LTI 返回的翻译用于对应事务，不作为跨事务的翻译缓存。

## 位宽与参数

本例配置 `C_VC_COUNT=4`；LACREDIT 每 VC 一位，展开为 4 位，LAVC 选择字段宽度按 `$clog2(C_VC_COUNT)` 得 2 位。若对端只有 1 个 VC，按规范处理常量/省略字段而非声明负范围。LAVALID、LRVALID、LCVALID 各 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_lti_lmopenreq / i_lti_lmopenack | 输出/输入，各 1 位 | 协商打开；确认链路和 credit 后才提出新请求。 |
| o_lti_lavalid / i_lti_lacredit | 输出 1 位 / 输入 `C_VC_COUNT` 位 | LA 请求有效高，credit 按虚通道分别记账。 |
| i_lti_lrvalid / o_lti_lcvalid | 输入/输出，各 1 位 | 分别处理翻译响应和相应完成，各通道遵循自己的流控。 |

</div>

## 功能实现

区分 LA 请求、LR 响应与 LC 完成；关闭前排空规定的在途项。详见 [LTI 规范](https://documentation-service.arm.com/static/668664729082ad344b14bfae)。

## 输入组合与预期效果

- 两个连续事务访问同一虚地址：上一个响应不能授权把翻译缓存后跳过下一笔；LA 没有可用 credit 时保留请求。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
