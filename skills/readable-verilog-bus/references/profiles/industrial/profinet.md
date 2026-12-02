# PROFINET 接口设计

## 模块边界

示例 profinet_io_device 连接认证协议栈或通信控制器的过程数据侧。确认模块/子模块、GSDML、周期、同步等级和状态字段。

## 位宽与参数

过程数据长度由 GSDML 与连接建立时的配置确定。例如每周期 8 字节输出即 64 位本地映像；IOPS/IOCS 的线级字段与应用侧布尔质量标志分开映射。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_profinet_cycle / i_profinet_output_good | 输入，各 1 位 | 周期边界与数据状态良好需同时满足应用规则。 |
| i_profinet_output_data / o_profinet_input_data | 入/出，各 C_PROCESS_BITS 位 | 按项目模块布局分配字节。 |
| o_profinet_input_valid | 输出，1 位 | 本例新采样已可用于该周期。 |

</div>

## 功能实现

将控制器输出与设备输入分别双缓冲。实时帧的调度和 IRT 同步由选定硬核/协议栈负责；参数与诊断记录走对应非周期路径。

## 输入组合与预期效果

- 交换两个相邻子模块的不同标记值可检出映像偏移错误；周期到但质量为 bad 时，不对外报告新鲜有效样本。

参考：[PI PROFINET Design Guideline](https://me.profibus.com/fileadmin/media/downloadsection/installation_guide/PROFINET_Design_Guideline_8062_V159_Jan25.pdf)。
