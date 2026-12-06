---
name: readable-verilog-pds-ip-configurator
description: Select, configure, regenerate and integrate IP for a Pango PDS target. Verify saved parameters, generated interfaces and project registration.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · IP 选择、配置与生成

在紫光同创 PDS 中为指定器件新建、修改或重生成 IP，核对实例参数、生成文件与上层绑定。

## 输入与适用范围

需要目标系列、器件、封装和速度级，目标模型与实例名，以及调用方要求的功能和端口。已有实例同时取得原 IDF、外部输入和正在使用的源清单。

## 工程操作

1. 选模型。新建时在 IP Compiler 选择支持目标系列的模型，从模型目录读取默认值、可选值和参数依赖。修改已有实例时先读 IDF，保留未请求变更的配置；可重生成的核直接复用已确认 IDF。
2. 配置并生成。对提供受支持 XML 目录及 Verilog 包装的模型，可用下方通用入口将指定属性覆盖到模型默认配置；其他模型使用自身向导。显式核对器件限制、参数联动、时钟与复位，生成失败时保留原生日志。
3. 读回并注册。比对生成后 IDF 的实例身份、目标与指定参数；从 file_list/source 及模型文档取得实际综合源、仿真源、头文件和辅助数据。核对父工程的活动设计根与源集，不把例化模板当作实现。

## 按交付目标核对结果

| 请求 | 从哪里开始 | 完成时核对 |
|---|---|---|
| 新建单个核 | 目标器件的模型目录及参数契约 | 模型身份、实例名、目标四项、保存的配置与新生成的源清单 |
| 修改已有实例 | 原工程的 IDF 和被引用的初始化文件 | 只出现预期参数变化；包装声明、父实例和约束仍能绑定 |
| 恢复生成物 | 已确认的 IDF、模型与外部数据 | 原生生成器成功、实际产物非空，编译使用本轮文件 |
| 诊断生成或接入失败 | 第一条原生错误、实例配置及实际源集 | 区分参数拒绝、许可/模型缺失、生成不全和父工程绑定错误 |

## 如何检查模型身份、参数依赖和实际生成物

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 模型 | 先读取目录的 name/vendor、supported/family 和 device 限制，再检查参数的类型、默认值、静态范围与枚举。通用生成脚本的 --describe 只做发现。 | 系列匹配但器件落在排除表时应停止；非该 XML 目录模式走原生 IP Compiler。 |
| 变更 | 对已有实例从 IDF 读回未修改前的值，记录本次变更键及理由。时钟选择、端口模式、输出寄存和初始化属于可联动字段，重新打开保存配置确认。 | 未知键、重复参数或联动不合法时保留错误；不要通过修改生成包装绕开模型检查。 |
| 产物 | 检查生成日志尾部、wrapper 的 module 声明、IDF 回写的 file_list/source 及头文件/初始化文件，然后从上层编译记录确认只绑定本实例。 | 模型能生成但父工程仍读旧实体时，先修源集，再做功能或实现验收。 |

### 如何证明改的是正确实例

修改已有 IDF 时，先选一项可能改变包装端口或输出延迟的参数。保留修改前的 IDF 和实际包装声明，核对重开后的值与 file_list/source，并在父工程中确认编译日志加载的新文件。对于参数耦合的模型，以生成器首条错误和模型规则识别失败原因。

## 执行入口

- [generate_from_catalog.py](scripts/generate_from_catalog.py)：从目标族受支持的 XML 模型读取默认值和静态约束，生成具名 Verilog 实例，并检查 IDF、包装和综合源清单。
- [check_idf.py](scripts/check_idf.py)：核对已有 IDF 的实例、指定参数及可选包装模块；--generate-with 可从干净实例副本执行原生生成。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/generate_from_catalog.py --describe --model <模型目录>
python scripts/generate_from_catalog.py --model <模型目录> --output <新目录> --generator <ip_generate> --family <系列> --device <器件> --package <封装> --speedgrade=<速度级> --instance <实例名> --set <参数名=值>
```

## 验收与停止条件

参数越界、生成日志含错误、目标读回不同或源清单缺件时，应停在该阶段并返回缺项。按核的契约验收：运算 IP 核对符号、位宽与流水延迟；时钟 IP 核对输出与锁定；存储或接口 IP 核对事务条件。分别记录配置匹配、原生生成、父层展开、功能验证及所请求的实现阶段。

## 本技能示例

用 `$readable-verilog-pds-ip-configurator 读回IDF现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。独立演练包含乘法器参数越界，以及同钟 FIFO 的满空边界验证。见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [PDS 官方入口：随软件提供的 IP Compiler 和 Tcl 手册](https://www.pangomicro.com/resources/software/pds/)
- [Logos 专用 RAM 模块用户指南，FIFO 模式](https://www.pangomicro.com/en/uploads/13549826_1711095796.pdf#page=19)
- [Logos DRM 用户指南，第 7 章配置示例](https://www.pangomicro.com/en/uploads/13549826_1711095796.pdf#page=71)
- [AMD UG900：xelab](https://docs.amd.com/r/en-US/ug900-vivado-logic-simulation/xelab)
