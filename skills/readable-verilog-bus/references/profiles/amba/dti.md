# DTI 接口设计

## 模块边界

示例 `dti_tbu_message_adapter` 封装 TBU 到 TCU 的翻译消息。DTI 为消息协议；以下是本地消息队列的示例端口名和极性，线级传输与编码由所选 Issue/传输层决定。

## 位宽与参数

本地队列示例取 `C_MSG_BITS=128`、`C_RSP_BITS=64`，分别定义请求和响应队列载荷；可换为其他正整数字宽，但须定义多拍消息拆装。这里是包装队列宽度，DTI 线级消息的字段与长度以所选版次/传输层为准。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_dti_msg_valid / i_dti_msg_ready / o_dti_msg_payload | 出/入/出，1 / 1 / `C_MSG_BITS` 位 | 本地队列在时钟上升沿双高接收编码好的请求。 |
| i_dti_response_valid / i_dti_response_payload | 输入，1 / `C_RSP_BITS` 位 | 解包翻译结果、故障或失效消息，按规定标识关联。 |
| o_dti_cache_hit | 本地输出，1 位 | 本例有效缓存条目命中时为高。 |

</div>

## 功能实现

将事务 ID、权限和缓存有效性分别记录；完成要求的失效处理后才返回相应确认，避免旧翻译继续命中。

## 输入组合与预期效果

- 同一地址翻译并缓存后，TCU 要求失效；完成失效后再访问须重新翻译或报告故障，不能重用已撤销结果。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
