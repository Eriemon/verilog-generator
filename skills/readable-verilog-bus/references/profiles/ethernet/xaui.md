# XAUI 接口设计

## 模块边界

示例 xaui_xgxs_port 连接本板 XGXS 到对端 XGXS。标出 GT 参考时钟、板上差分对与并行 XGMII 用户口，勿把 XAUI 当 40G XLAUI。

## 位宽与参数

每方向 4 lane×3.125 GBd NRZ、8b/10b；净编码容量 10 Gbit/s。示例核的 XGMII 可为 64 位 SDR、8 位控制，具体以配置为准。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_xaui_tx_p / o_xaui_tx_n / i_xaui_rx_p / i_xaui_rx_n | 出/出/入/入，每个向量 4 位 | 每个索引对应一对差分线，由 GT/专用 PHY 驱动。 |
| i_xaui_refclk_p / i_xaui_refclk_n | 输入，各 1 位 | 本例板上 GT 参考时钟，不是从 MAC 输出的数据。 |
| i_xaui_xgmii_txd / i_xaui_xgmii_txc | 入 64/8 位 | MAC 至 XGXS 的一个并行字；控制标记随字节 lane。 |
| o_xaui_aligned | 本地输出，1 位 | 全部 lane 达到所需同步和对齐条件。 |

</div>

## 功能实现

核对每条 lane 的码组同步、lane 映射和条带化/去偏斜；控制字符与普通字节分别解释。

## 输入组合与预期效果

- 一条 lane 尚未同步时不提交正常链路状态；用各 lane 不同的字节序列查顺序互换。

参考：[AMD XAUI PG053](https://docs.amd.com/api/khub/documents/JtChq_bN_U_ugXf0mZMYTA/content)。
