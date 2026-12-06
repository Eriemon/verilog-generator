---
name: readable-verilog-gowin-ip-configurator
description: Create, modify or regenerate a Gowin IP instance; check its saved properties, generated design files and registration in the active project.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · IP 选择、配置与生成

在目标 Gowin 工程内配置单个 IP，验证原生生成结果及其工程归属。

## 输入与适用范围

取得 .gprj、目标器件、核标识、模块名、待变更属性和调用方接口。先确定是新建实例、修改已有实例还是仅恢复生成文件。

## 工程操作

1. 新实例用 IP Core Generator 或 create_ipc；已有 .ipc 用 read_ipc。用 get_ips 解析唯一实例，再以 list_property / report_property 查看实际键、当前值及依赖选项，合法值查该核的指南。
2. 在打开的工程中对目标对象设置本次属性，生成目标并读回保存配置。多个实例命中、参数不存在或组合被拒绝时停在该项，记录原值与原始消息。
3. 核对工程启用的生成包装、综合模型、仿真源和初始化数据。若同一个模块名来自两条路径，先确认实际采用哪份，再运行上层展开与核类型相符的功能检查。

## 属性查询、生成与活动源登记

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 实例选择 | 在当前器件工程用 create_ipc 或 read_ipc 得到实例；get_ips 必须定位到一个对象。先列实际属性再依据该核手册确定类型和合法组合。 | 没有命中或命中多个时停止；使用完整对象身份而非宽泛通配。 |
| 变更与再生 | 用 report_property 留下写前值；set_property 后再次读回，再 generate_target。涉及初始化文件时检查生成工作目录可以读取其内容。 | 原生工具拒绝某个组合时，保留第一条错误并在原始工作副本重新开始。 |
| 父工程 | 重开工程核对模块名及 enabled 源，区分生成实现与仿真模型；对父实例检查端口、时钟、复位和延迟。 | 端口宽度没变不代表参数已生效，仍要核对配置和适用的功能刺激。 |

### 如何证明改的是正确实例

指定单个实例后先列出允许的属性，再提交本次变更。生成后同时比对保存属性、核的 Verilog 包装和父设计源集；若只改了同步读的输出寄存器，即使端口表相同，仿真也要检查读延迟。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```tcl
set target [get_ips $instance_name]
list_property $target
report_property $target
```

## 执行入口

- [configure_instance.tcl](scripts/configure_instance.tcl)：已有工程、一个 IP 实例和属性字典 → 原生属性查询、写入和 generate_target。
- [read_ports.py](scripts/read_ports.py)：从可展开的 Verilog 及依赖读取所选顶层的真实端口，仅核对接口。

命令形式（以实际工程输入替换占位符）：

```tcl
source scripts/configure_instance.tcl
configure_instance $instance_name $requested_properties
```

## 验收与停止条件

交付实例身份、变更属性清单、生成路径和实际端口。复用时可导出该实例的 IP Tcl；仅成功列出目录或输出 Tcl 不构成生成通过。

## 本技能示例

用 `$readable-verilog-gowin-ip-configurator 读回IP 实例现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。具体输入、正反例和复现命令见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [SUG1220 Tcl 命令指南：IP 生成流程](https://cdn.gowinsemi.com.cn/SUG1220.pdf#page=79)
