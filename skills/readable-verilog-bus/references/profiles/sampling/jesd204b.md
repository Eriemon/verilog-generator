# JESD204B 接口设计

## 模块边界

示例 jesd204b_adc_transport 位于链路 IP 的解帧/样本侧。板级 GT、器件时钟、可选 SYSREF、SYNC~、多 lane 对齐与应用并口分层确认。

## 位宽与参数

列出 L 个 lane、M 个转换器、每转换器每帧 S 个样本、分辨率 N、传输字宽 N′、每 lane 每帧 F 个 octet、每多帧 K 帧。常规非额外填充映射满足 `8*L*F=M*S*N′`。例 L=2、M=2、S=1、N=14、N′=16，F=2；100 MSPS 时每 lane 为 2.0 Gbit/s（8b/10b）。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_jesd204b_device_clk / i_jesd204b_sysref | 输入，各 1 位 | 本例 Subclass 1，按规定相位采 SYSREF 建立可重复的时序基准。 |
| o_jesd204b_sync_n | 输出，1 位 | 本例为 ADC 链路的接收端，向发送端请求同步；板上缓冲/极性另核。 |
| o_jesd204b_samples / o_jesd204b_samples_valid | 出 M×N 位/出 1 位 | 本例每组各通道一个去填充样本，用户时钟按传输层配置。 |

</div>

## 功能实现

按 CGS、ILAS、数据阶段定位失败，核对 ILAS 配置、lane 顺序及字节位置。确定性延迟需在多次复位/重新建链后测相同标记到输出的拍差。

## 输入组合与预期效果

- 给两转换器不同的递增码，验证 16 位传输字还原为正确的 14 位样本；扰乱 lane 顺序时检查对齐与通道身份。
- SYSREF 或多器件参考不同步时，链路可能仍有数据，不能据此宣布相位一致。

参考：[ADI JESD204 接口框架](https://developer.analog.com/docs/hdl/library/jesd204/) · [Subclass 与确定性延迟](https://www.analog.com/en/resources/technical-articles/demystifying-deterministic-latency-within-jesd204b-converters.html)。
