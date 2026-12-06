---
name: readable-verilog-fuxi-netlist-debug-insert
description: Configure Fuxi Debug Insert on a synthesized AMV netlist and verify DXC registration, probe ordering and resulting implementation.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · 综合网表调试探针插入与验证

从本轮综合网表上的真实节点产生并验证在线调试约束。

## 选择入口与准备材料

目标器件与当前 Fuxi 需提供 Debug Insert；输入为本轮综合网表 .amv、工程、采样域、欲观察的信号和 EMB 预算。与手工 RTL 例化 Debugware 任选其一。

开始前应能定位：Fuxi 工程、器件、顶层、综合 AMV、采样域及有序位段、LA 模式与深度、EMB 预算和启用的插入方式。

## 工程操作

1. 完成综合后，在 Tools → Debug Insert 或 Synthesize → Open Synthesized Design 的入口打开实际 AMV。检查 RTL 标记在网表中的真实名称与位序，选择 LA Core 个数和触发模型。

2. 配置时钟、数据宽度、深度与触发信号，生成 .dxc，并在工程层次与文件视图核对文件和启用状态。重新打开核实所选节点；多核/多窗口按器件与资源限制处理。

3. 通过工程实现流程将 DXC 描述的调试核加入综合网表，检查 JTAG 资源冲突、EMB 用量和本轮 ACF。手工 TAP 与自动插入同时启用可能导致布局失败。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 标记了信号却在列表里找不到 | 核对是否重新综合、AMV 根是否正确，以及优化后名称或标记是否保留。 | 找不到的位列为缺项，不用另一条同名网补上。 |
| 生成了 DXC 但布局阶段报 JTAG 冲突 | 核对已有手工 Debugware 实例与自动 DXC Enable，保留一种与设计一致的方式后重建。 | 配置读回不证明调试硬核资源已合法分配。 |
| 码流生成后没有正确采集 | 核对本轮 ACF 与 ADF、LA 核及采样时钟。属于 Real Time Debug 的采集问题另取会话证据。 | 返回实际插入、实现及波形状态各自的证据。 |

## 证据与验收

配套 ADF 用于后续 Real Time Debug；只生成 DXC 时只报告配置已保存，不报告已经插入或抓波。依据为原厂 Fuxi User Guide 入口及京微齐力署名的 Debug Insert 工具说明。

[check_debug_binding.py](scripts/check_debug_binding.py) 用于AMV、DXC 与采样核信号约束核对。从本次 AMV、DXC 和工程启用状态读取字段，按原生显示顺序填写采样与触发位。保留原始工程和文件，此 JSON 是对照清单。 即使字段匹配也只证明保存配置吻合。是否真正插入要看本轮实现日志、资源变化与 ACF；是否抓到触发还需真实会话。

## 本技能示例

调用 `$readable-verilog-fuxi-netlist-debug-insert 在当前 AMV 中为 wr_en 和 wr_data 选择采样域，生成并启用 DXC，验证实现中对应的调试核和有序位段。`。从技能目录打开[核对 Debug Insert 单元与启用的 DXC](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_debug_binding.py examples/plan.json examples/saved.json
python scripts/check_debug_binding.py examples/plan.json examples/conflict.json
```

第一条各项匹配；第二条同时标明手动 Debugware 和活动 DXC，应非零退出。把数据位调换顺序也会触发差异。

## 官方文档依据

[福晞软件用户手册官方入口](https://www.hercules-micro.com/index/index/technology) · [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
