# 紫光同创 PDS · 核对写入与设计侧反馈

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。按同一设备、构建、核及探针标识转录会话，保留原始值、请求值、写回值、独立反馈及恢复值。只读任务直接交付原生读数，不使用写入用例作为通过条件。

- [plan.json](plan.json)
- [observed.json](observed.json)
- [no_feedback.json](no_feedback.json)

## 正常与失败用例

```shell
python scripts/check_probe_transaction.py examples/plan.json examples/observed.json
python scripts/check_probe_transaction.py examples/plan.json examples/no_feedback.json
```

第一条传回空 issues。第二条的设置寄存器已经变为 1，但设计反馈仍为 0，应非零退出并指出反馈差异。

## 原生入口操作示例

从已连接会话枚举器件和 DVIO，使用本轮显示的两个索引读取目标。`read_dvio` 顺序刷新输入与输出视图。ProbeOut 显示的是驱动设定，响应须在独立 ProbeIn 或下游采样上读回。 [read_dvio.tcl](../scripts/read_dvio.tcl)

```tcl
source scripts/read_dvio.tcl
# device_index 和 core_index 取自本次枚举
read_dvio $device_index $core_index
```

## 回到工程中复验

以《DVIO IP User Guide》UG062007、Fabric Debugger 用户手册 DVIO Tcl 部分为依据。交付可追溯的读、写、观察与恢复记录。 教学记录来自假定的普通测试使能。实际输出若会引起复位、停钟、链路断开或不可逆动作，不以此示例自动驱动。

[检查器](../scripts/check_probe_transaction.py)。
