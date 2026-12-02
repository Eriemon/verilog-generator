# ACE5 接口设计

## 模块边界

示例 `ace5_cache_port` 对接指定 ACE5 对端。用 [ACE](ace.md) 描述完整缓存 snoop 通道；另确认 ACE5 版本及可选属性。

## 位宽与参数

本例 CRRESP[4:0] 固定 5 位；ACVALID/ACREADY、CRVALID、CDVALID/CDLAST 各 1 位。配置 `C_DATA_WIDTH=128` 的 CD 通道每拍 16 字节，64 字节缓存行需 4 拍。其他 Issue 的附加属性须单列。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_ace_acvalid / o_ace_acready | 输入/输出，各 1 位 | 接受对本缓存行的 snoop。 |
| o_ace_crvalid / o_ace_crresp | 输出，1 / 5 位 | 按查询得到的状态编码并保持到 CRREADY。 |
| o_ace_cdvalid / o_ace_cdlast | 输出，各 1 位 | 在需要回传数据时按 CDREADY 消费拍。 |

</div>

## 功能实现

明确所选版本与互连实际支持的一致性事务，不把新版可选扩展当作必有信号。

## 输入组合与预期效果

- 同一行先由本端写脏，再收到对端读请求：用已选事务核对旧所有权、返回值和最终状态，分别插入 CR/CD 背压。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
