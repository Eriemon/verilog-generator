# 3G-SDI 接口设计

## 模块边界

示例 `sdi_3g_mapping_select` 接收 3G 输入；在设计时或检测后明确 Level A、Level B-DL 或 B-DS。

## 位宽与参数

串行速率约 2.97 Gbit/s（含相应分数速率）。示例包装端口为 C_STREAMS 个 10 位字，本例预留 4 个槽即 40 位；实际有效槽、CE 和复用顺序取决于核配置与映射。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sdi_streams | 输入，10×C_STREAMS 位 | 本地并行样本槽，逐一记录与核 DS 端口的对应。 |
| i_sdi_level_b / i_sdi_word_ce | 输入，各 1 位 | 本例高指示 B 映射；有效字节拍才推进。 |
| o_sdi_mapping_valid | 输出，1 位 | 识别的制式及载荷标识与启用的映射相符时为高。 |

</div>

## 功能实现

Level A 直接映射和 Level B 虚拟链路须采用对应的重组规则。模式识别或 ST 352 载荷标识不足时先保持未确认。

## 输入组合与预期效果

- 用同一目标画面分别给 Level A 与 B-DL 的合法序列，比较重组后的像素位置；B-DS 则分开核对两路业务。

参考：[AMD UHD-SDI 数据流映射](https://docs.amd.com/r/en-US/v_smpte_uhdsdi/Core-Overview) · [RX 子系统配置](https://docs.amd.com/r/en-US/pg290-v-smpte-uhdsdi-rx-ss/Core-Configuration-Tab)。
