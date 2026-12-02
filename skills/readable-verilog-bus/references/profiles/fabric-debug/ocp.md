# OCP 接口设计

## 模块边界

示例 ocp_register_target 为 OCP slave。先取得两端的 OCP 参数，区分无突发、分离写数据、标签/线程和响应流控。本表选择独立写数据阶段，方向相对 target。

## 位宽与参数

例 C_ADDR_BITS=32、C_DATA_BITS=32、选择 byteen=1、mdatabyteen=0，在请求阶段锁存 4 位 MByteEn；MCmd 为 3 位、SResp 为 2 位。可选信号是否存在由 profile 而非模块名决定。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| i_ocp_clk / i_ocp_mcmd / i_ocp_maddr | 入 1/3/C_ADDR_BITS 位 | 本例在上升沿以非 IDLE 的命令及地址发起请求。 |
| o_ocp_scmdaccept / i_ocp_mdatavalid / o_ocp_sdataaccept | 出/入/出，各 1 位 | 分别确认命令阶段和已配置的数据阶段。 |
| i_ocp_mdata / i_ocp_mbyteen / o_ocp_sdata | 入/入/出，32/4/32 位 | 按字节使能写；读响应有效时给数据。 |
| o_ocp_sresp / i_ocp_mrespaccept | 出 2 位/入 1 位 | 本例启用响应接收，区分 NULL、DVA 和错误响应。 |

</div>

## 功能实现

三个阶段独立记账。若对端配置省略某个 accept，按该 profile 的默认语义重新核对；不可套用 AXI 五通道规则。

## 输入组合与预期效果

- 先接受写命令，再延迟两拍接受写数据，只执行一次副作用；读响应遇接收端暂停时核对 SResp 与 SData 的保持。

参考：[Accellera OCP 标准](https://www.accellera.org/downloads/standards/ocp) · [OCP 阶段与接受信号](https://accellera.org/images/resources/videos/Accellera-OCP-Tutorial-2014.pdf#page=32)。
