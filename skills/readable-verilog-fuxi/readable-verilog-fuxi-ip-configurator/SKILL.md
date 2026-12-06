---
name: readable-verilog-fuxi-ip-configurator
description: Select and configure an IP Wizard instance for a Fuxi project and check its generated modules, device models and parent connections.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · IP 选择、配置与生成

在 Fuxi IP Wizard 中配置、恢复和验证目标器件上的 IP 实例。

## 输入与适用范围

先从 HPR 读回目标器件和顶层，确定实例用途、已有配置、所需接口及会影响上层时序的参数。

## 工程操作

1. 从目标器件可用模型中选择核，核实属性范围再写入。新建时指定实例与生成位置；修改时记录原配置。若允许变化的只有一个参数，其他时钟、复位、极性和可选端口均需保留。
2. 重新生成并读取包装声明、底层原语/辅助模块和初始化数据。按 HPR 的活动源清单验证父实例绑定，再按当前器件配置 ModelSim 模型。使用已有工程提供的再生入口，不推测未公开的 Tcl 命令。
3. 按所选核验证关键行为。PLL 检查参考频率、输出和锁定，FIFO 检查空满和事务，Debugware 核对采样时钟与观测接口。若配置改变了端口或读写时序，还需复核父模块。

## 将 IP Wizard 配置交给父设计

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 选核 | 读取 HPR 器件和当前可用模型，区分已有实例修改与新建实例。确认目标时钟方案与端口时序要求。 | 若目录不支持请求，返回相冲突的配置和可信的备选范围。 |
| 生成 | 保存配置并读回时钟、宽度、延迟与辅助模块；把生成包装、其引用的原语、仿真模型和数据分别列入对应源集。 | 同名包装来自其他目标时，优先核对实际生成文件，不修改上层来适配错误模型。 |
| 接入调试 IP | 普通 IP 按接口契约验证。对 Debugware，手动 RTL 实例与综合网表自动 DXC 流程选择一种，确认没有重复占用 JTAG。 | 在 RTL 例化成功只说明源级连接，自动加入网表及在线触发须另有证据。 |

### 如何证明改的是正确实例

从 IP Wizard 的配置与生成文件确认实例名、目标系列及生成包装。若 HPR 已包含同名旧包装，先查实际启用项和父实例，再基于端口声明对照参数变更。

## 执行入口

- [read_ports.py](scripts/read_ports.py)：从可展开的 Verilog 及依赖读取所选顶层的真实端口，仅核对接口。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/read_ports.py --top <生成模块名> <包装文件> [依赖文件 ...]
```

## 验收与停止条件

返回保存配置、参数差异、生成模块与结果。仿真替身可验证上层协议；厂商 IP 的验收须注明实际绑定的模型。

## 本技能示例

用 `$readable-verilog-fuxi-ip-configurator 读回IP Wizard 实例现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。具体输入、正反例和复现命令见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
- [京微齐力 FIFO 用户指南：生成模型与仿真](https://www.hercules-micro.com/public/uploads/20230129/06cc8f6b550bc158e9fb9bfa0117268f.pdf#page=25)
