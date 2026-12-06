---
name: readable-verilog-efinity-hw-vio-debug
description: Use Efinity Debugger Virtual I/O to observe a design or change an authorized test input. Compare output readback with separate feedback and verify restoration.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 板上虚拟探针读写

明确读与写的对象、方向、作用时刻及其在真实设计中的可观察结果。

## 选择入口与准备材料

通过 Debugger 管理已生成并接入调试接口的 VIO；记录 USER TAP、core、探针方向、位宽及要测试的信号，注明是否仅观察。

开始前应能定位：目标器件、映像、核、探针方向与宽度、允许驱动值、已知基准值、独立反馈节点和观察时刻。

## 工程操作

1. 从 profile 区分用于观察的输入探针和驱动设计的输出探针，确认位序、同步时钟及初始输出。先读一个已知状态与板上条件核对。

2. 写入前记录初值，选择已授权的普通测试使能并限定宽度。通过独立的状态反馈或另一个输入 probe 确认设计在哪一拍接受了该值。

3. 若界面显示写入值但设计未改变，核对使能、复位、同步链与目标时钟。结束时恢复允许恢复的基准状态并取得读回。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 读数始终相同 | 用一个应随业务变化的观察点核实采样时钟、刷新方式和位序。 | 无法建立新读数时只报告通信状态。 |
| 写回一致、逻辑状态不变 | 将控制寄存器的回显与用户时钟域中的接受/反馈信号区分，核查使能和复位。 | 没有独立反馈时，结论限于写配置。 |
| 写后短暂生效或不能恢复 | 检查反馈时刻和设计自身驱动；记录最后实际值，停止继续试写。 | 恢复动作后另取一次读数，不能把发出的恢复请求当作恢复完成。 |

## 证据与验收

未接入独立反馈时只报告 VIO 设置读回，不宣称设计已经执行动作。

[check_probe_transaction.py](scripts/check_probe_transaction.py) 用于目标探针、写入响应、独立反馈与恢复读回。按同一设备、构建、核及探针标识转录会话，保留原始值、请求值、写回值、独立反馈及恢复值。只读任务直接交付原生读数，不使用写入用例作为通过条件。 教学记录来自假定的普通测试使能。实际输出若会引起复位、停钟、链路断开或不可逆动作，不以此示例自动驱动。

## 本技能示例

调用 `$readable-verilog-efinity-hw-vio-debug 用 Virtual I/O 核对 test_enable 的当前值。对允许写入的测试点执行一次变更，用独立反馈确认响应并记录恢复结果。`。从技能目录打开[核对写入与设计侧反馈](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_probe_transaction.py examples/plan.json examples/observed.json
python scripts/check_probe_transaction.py examples/plan.json examples/no_feedback.json
```

第一条传回空 issues。第二条的设置寄存器已经变为 1，但设计反馈仍为 0，应非零退出并指出反馈差异。

## 官方文档依据

[Efinity Software User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) · [Efinity Debugger Tutorial](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TUTORIALDBG)
