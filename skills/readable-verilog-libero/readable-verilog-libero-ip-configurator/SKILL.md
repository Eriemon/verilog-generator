---
name: readable-verilog-libero-ip-configurator
description: Configure Libero SoC Catalog components and verify their VLNV, generated HDL, SmartDesign connections and parent design hierarchy.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · IP 选择、配置与生成

在 Libero SoC 中选择、配置并生成 Catalog 组件，将它注册并连接到实际设计根。

## 输入与适用范围

取得系列、器件、现有组件名或期望功能、VLNV、时钟/复位以及要交付的综合和仿真结果。对于 SmartDesign，记录父设计和实例路径。

## 工程操作

1. 在 Catalog 选择当前器件支持的 core，或打开待修改的已有组件。检查当前 VLNV、参数键、范围及默认值；自动化时用该工程导出的 create_and_configure_core 参数，避免由文件名推测模型。
2. 保存参数后执行 generate_component，读回组件配置及生成的正式模块接口。同步更新 SmartDesign 的实例连接与设计根，生成上层 HDL，再构建设计层次。
3. 核对综合源、仿真列表、外部初始化文件和所用库。按需要验证时钟、寄存延迟或协议握手；若新端口未连接，先修正父设计而不是再次生成同一组件。

## 核身份、组件生成和 SmartDesign 登记分开检查

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| Catalog | 从项目器件中读取完整 VLNV 和可用参数，分别记录组件名与父设计实例名。 | 相同 display name 并不能证明库、核或配置相同。 |
| 生成 | 使用 create_and_configure_core 及本轮参数，再 generate_component。重开配置读回值，检查生成 HDL、模型和初始化数据。 | 组件目录出现但工具报告失败时保留首错；不能注册半生成结果。 |
| 绑定 | 父 SmartDesign 更新实例与端口后生成上层，build_design_hierarchy 并核对实际设计根。 | 端口一致也可能存在模式和读延迟差异，功能契约须由相应模型复验。 |

### 如何证明改的是正确实例

用实际 VLNV 和组件名锁定这一份配置，保存允许的参数值及生成记录。打开父 SmartDesign 核对端口变化；若父层仍引用旧引脚，记录组件已生成和父层仍需更新两个状态。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $exportedTcl -Pattern 'create_and_configure_core|core_vlnv|component_name|generate_component' -Context 0,1
```

## 执行入口

- [generate_catalog_core.tcl](scripts/generate_catalog_core.tcl)：在打开的 Libero 工程内创建新组件并原生生成。参数是 Catalog/导出 Tcl 中的 NAME:VALUE 列表。
- [read_ports.py](scripts/read_ports.py)：从可展开的 Verilog 及依赖读取所选顶层的真实端口，仅核对接口。

命令形式（以实际工程输入替换占位符）：

```tcl
source scripts/generate_catalog_core.tcl
generate_catalog_core $catalog_vlnv $new_component $parameter_list
```

## 验收与停止条件

交付组件身份、保存配置、再生脚本/输入、父实例绑定和阶段结果。仅有 Catalog 条目或生成的例化模板时标记尚待生成/展开。

## 本技能示例

用 `$readable-verilog-libero-ip-configurator 读回组件配置现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。具体输入、正反例和复现命令见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [Libero：创建设计、配置组件与仿真源](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-BA52F539-E830-4341-B5FA-D07408FE99BC.html)
- [Libero SoC Tcl Command Reference Guide](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/swdocs/libero/libero_soc_tcl_cmd_ref_ug_2025_1.pdf)
