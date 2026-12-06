---
name: readable-verilog-lattice-ip-configurator
description: Configure device-supported IP in Diamond IPexpress, Radiant IP Catalog or the iCEcube2 module generator, and verify the active implementation and generated interfaces.
metadata:
  version: "v1.0.0"
---

# Lattice · IP 选择、配置与生成

为 Lattice 工程配置和生成一个 IP，并确认使用的生成器、器件、实现与源集一致。

## 输入与适用范围

先确认软件和活动工程：Diamond 读取 LDF，Radiant 读取 RDF，iCEcube2 读取目标工程及选择的前端；同一器件可用多种工具时沿用工程的生成方式。

## 工程操作

1. Diamond 用 IPexpress 打开当前模型或已保存的实例；Radiant 用 IP Catalog 核对模型、IPX 及当前 implementation 的关联；iCEcube2 按器件从对应模块生成器配置，检查其实际支持的属性与产物。
2. 按功能列出参数、允许范围、父接口和延迟，保存后重开核对。分别追踪综合包装、功能模型、初始化数据与约束。评估板约束只在本工程确需时纳入。
3. 在活动实现中绑定单一实例，按所选工具的模型和库展开。生成的模块名、端口、时钟或延迟发生变化时，返回到父实例和约束核对。

## 针对生成器和 implementation 分别验收

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 目录 | Diamond 使用 IPexpress；Radiant 从 IP Catalog 查看项目和 IPX；iCEcube2 使用该器件模块生成器。先核对功能和支持器件，再决定参数。 | 不能将另一套工具的工程描述当成当前核的可编辑配置。 |
| 生成件 | 读回生成包装、参数、初始化与接口约束，并区分评估工程、实现文件及仿真模型。 | 只有评估设计能跑时，检查父 implementation 使用哪套输入。 |
| 接入 | 对上层实例逐项比对宽度、时钟、复位、可观察延迟，库和功能模型来自对应工具链。 | 若配置改变了接口，重新展开以上层为根的设计，而不只单独编译生成核。 |

### 如何证明改的是正确实例

在原工具链中保留 IP 配置及其生成清单，核对选定器件、实例根和当前 implementation。对于跨工具工程，分别验证每一阶段能加载的包装与模型，不以另一工具生成的同名实现替代。

## 执行入口

- [read_ports.py](scripts/read_ports.py)：从可展开的 Verilog 及依赖读取所选顶层的真实端口，仅核对接口。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/read_ports.py --top <生成模块名> <包装文件> [依赖文件 ...]
```

## 验收与停止条件

交付工具、器件、实例来源、读回参数与工程关联。能在某个仿真库展开不足以证明实际 implementation 也使用了同一个核。

## 本技能示例

用 `$readable-verilog-lattice-ip-configurator 读回IP 配置现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。具体输入、正反例和复现命令见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [Diamond IPexpress 与 Radiant IP Catalog](https://www.latticesemi.com/en/Support/LatticeIPSupport)
- [iCE40 PLL Module Generator](https://www.latticesemi.com/api/document/download?id=52236#page=23)
