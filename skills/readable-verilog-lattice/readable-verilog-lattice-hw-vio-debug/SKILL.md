---
name: readable-verilog-lattice-hw-vio-debug
description: Use supported virtual switches and LEDs in Lattice Reveal Controller to exercise an authorized input, observe independent design feedback and verify restoration.
metadata:
  version: "v1.0.0"
---

# Lattice · 板上虚拟探针读写

明确读与写的对象、方向、作用时刻及其在真实设计中的可观察结果。

## 选择入口与准备材料

适用于器件与工程支持 Reveal Controller 的场景，目标是通过已实现的 Controller 观察/驱动设计。先核对虚拟开关、LED 的通道定义、位宽、时钟与初值。

开始前应能定位：目标器件、映像、核、探针方向与宽度、允许驱动值、已知基准值、独立反馈节点和观察时刻。

## 工程操作

1. 连接匹配的目标与 Controller 核，读取虚拟 LED 的基准状态；区分单次刷新和连续刷新。虚拟开关驱动设计，从 FPGA 输出回读的 LED 才可作为独立反馈。

2. 写入前记录旧值和预期可观察效果。一次只改变已批准的通道，核对工作模式、时钟域及同步后的反馈；多位总线要声明数值显示进制和位序。

3. 若开关状态已更新而 LED 未变，核对反馈选择和采样模式；结束后恢复原值。对于由硬件持续更新的状态，只按原生能力观察。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 读数始终相同 | 用一个应随业务变化的观察点核实采样时钟、刷新方式和位序。 | 无法建立新读数时只报告通信状态。 |
| 写回一致、逻辑状态不变 | 将控制寄存器的回显与用户时钟域中的接受/反馈信号区分，核查使能和复位。 | 没有独立反馈时，结论限于写配置。 |
| 写后短暂生效或不能恢复 | 检查反馈时刻和设计自身驱动；记录最后实际值，停止继续试写。 | 恢复动作后另取一次读数，不能把发出的恢复请求当作恢复完成。 |

## 证据与验收

仅对支持 Reveal Controller 的 Diamond/Radiant 器件执行；不能把 iCEcube2 的普通 GPIO 当作在线虚拟探针。

[check_probe_transaction.py](scripts/check_probe_transaction.py) 用于目标探针、写入响应、独立反馈与恢复读回。按同一设备、构建、核及探针标识转录会话，保留原始值、请求值、写回值、独立反馈及恢复值。只读任务直接交付原生读数，不使用写入用例作为通过条件。 教学记录来自假定的普通测试使能。实际输出若会引起复位、停钟、链路断开或不可逆动作，不以此示例自动驱动。

## 本技能示例

调用 `$readable-verilog-lattice-hw-vio-debug 用 Reveal Controller 核对 test_enable 的当前值。对允许写入的测试点执行一次变更，用独立反馈确认响应并记录恢复结果。`。从技能目录打开[核对写入与设计侧反馈](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_probe_transaction.py examples/plan.json examples/observed.json
python scripts/check_probe_transaction.py examples/plan.json examples/no_feedback.json
```

第一条传回空 issues。第二条的设置寄存器已经变为 1，但设计反馈仍为 0，应非零退出并指出反馈差异。

## 官方文档依据

[Reveal 使用指南：Controller 与调试](https://www.latticesemi.com/api/document/download?id=53770)
