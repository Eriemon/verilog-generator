# CXS 接口设计

## 模块边界

示例 `cxs_link_tx` 为 CXS 发射端。确认版本、flit 位宽和控制字段，在链路激活与 credit 记账后发送。

## 位宽与参数

本例 `C_FLIT_BITS=256`，对照选定 Issue 与对端选择 256/512/1024；CXSDATA 声明 `[C_FLIT_BITS-1:0]`。CXSVALID、激活和 credit 控制各 1 位。包边界控制字段宽度须按 flit 位宽及每 flit 包数查表。[Arm CXS 信号宽度表](https://documentation-service.arm.com/static/5f915d17f86e16515cdc3b2a#page=20)

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_cxs_activereq / i_cxs_activeack | 输出/输入，各 1 位 | 激活请求/应答高，按状态序列启动。 |
| i_cxs_crdgnt / o_cxs_crdrtn | 输入/输出，各 1 位 | 授予与归还未用 credit。 |
| o_cxs_valid / o_cxs_data | 输出，1 / `C_FLIT_BITS` 位 | valid 高发送 flit，并消耗规定 credit。 |

</div>

## 功能实现

分开链路激活、有效数据和未用 credit 归还，停用前核对在途状态。

## 输入组合与预期效果

- 链路已激活、仅余一个 credit 且有两个待发 flit：第一笔发送后等待新授予，不能连续发两笔。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。
