---
name: readable-verilog-libero-hw-vio-debug
description: Read or write supported register bits through SmartDebug Active Probes. Verify the selected bit, transient write response, independent design observation and restoration.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 板上虚拟探针读写

明确读与写的对象、方向、作用时刻及其在真实设计中的可观察结果。

## 选择入口与准备材料

限定为所支持器件上的 Active Probe 操作。这里对应在线读写目标状态；它不是一个可以持续强驱任意组合网的 VIO IP。

开始前应能定位：目标器件、映像、核、探针方向与宽度、允许驱动值、已知基准值、独立反馈节点和观察时刻。

## 工程操作

1. 在 Debug FPGA Array 中选择 Active Probes，按实际层次及寄存器选择可读/可写对象。先 Read Active Probe，记录地址或探针身份、当前值和用户时钟状态。

2. 获得写入范围后指定 Write Value，再执行 Write Active Probes。设计可能在下一拍重新覆盖该状态，故应记录写入后的采样时刻及设计侧的独立反馈。

3. 若值瞬间改变又被覆盖，先查该寄存器的驱动条件；不可将一次写入等同于持续 force。对只能读取或状态不可逆的探针，停在只读观察。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 读数始终相同 | 用一个应随业务变化的观察点核实采样时钟、刷新方式和位序。 | 无法建立新读数时只报告通信状态。 |
| 写回一致、逻辑状态不变 | 将控制寄存器的回显与用户时钟域中的接受/反馈信号区分，核查使能和复位。 | 没有独立反馈时，结论限于写配置。 |
| 写后短暂生效或不能恢复 | 检查反馈时刻和设计自身驱动；记录最后实际值，停止继续试写。 | 恢复动作后另取一次读数，不能把发出的恢复请求当作恢复完成。 |

## 证据与验收

交付读前、写入、独立反馈与恢复/重新初始化的真实证据。仅有通信成功不表明设计接受了预期动作。

[check_probe_transaction.py](scripts/check_probe_transaction.py) 用于目标探针、写入响应、独立反馈与恢复读回。按同一设备、构建、核及探针标识转录会话，保留原始值、请求值、写回值、独立反馈及恢复值。只读任务直接交付原生读数，不使用写入用例作为通过条件。 教学记录来自假定的普通测试使能。实际输出若会引起复位、停钟、链路断开或不可逆动作，不以此示例自动驱动。

## 本技能示例

调用 `$readable-verilog-libero-hw-vio-debug 用 Active Probe 核对 test_enable 的当前值。对允许写入的测试点执行一次变更，用独立反馈确认响应并记录恢复结果。`。从技能目录打开[核对写入与设计侧反馈](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_probe_transaction.py examples/plan.json examples/observed.json
python scripts/check_probe_transaction.py examples/plan.json examples/no_feedback.json
```

第一条传回空 issues。第二条的设置寄存器已经变为 1，但设计反馈仍为 0，应非零退出并指出反馈差异。

## 官方文档依据

[SmartDebug Active Probes 的读写范围](https://onlinedocs.microchip.com/oxy/GUID-7A1C7D25-908D-4003-9212-0CE8E7EF5F1C-en-US-3/GUID-99B69809-7B5B-4616-A1B1-F705B13FD7F0.html) · [Libero Design Flow：Debug Design 与 Identify](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-379E48FA-E0B8-467F-9C7B-F8731AB58130.html)
