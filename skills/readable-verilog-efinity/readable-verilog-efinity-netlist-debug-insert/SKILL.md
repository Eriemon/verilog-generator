---
name: readable-verilog-efinity-netlist-debug-insert
description: Use the Efinity Debug Wizard to select post-map nets and verify logic analyzer probe roles, capture depth and JTAG access.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 网表调试探针配置与验证

在 Efinity Debug Wizard 中对当前 Post-Map 网表插入并检查逻辑分析核。

## 输入与适用范围

准备本轮映射结果、被观察的寄存器/网络、采样域、探针角色、深度及可用 USER TAP。已有 profile 时核对它属于哪个构建。

## 工程操作

1. 从 Post-Map 选择实际信号；按域和位宽检查探针集合。时钟域未确定或信号已优化时先定位驱动和支持的调试方式。
2. 配置 Data Only、Trigger Only 或组合角色及窗口，启用 Auto Instantiation 后保存 profile。重开并读回核名、采样深度和位段，核对 JTAG 接口及当前工程关联。
3. 需要实现时重新编译带核设计，确认资源和时序；需要硬件采集时使用配套 profile 与新位流配置触发，记录实测结果。

## 核对调试插入的三个身份

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 网表与 TAP | 从本轮 Post-Map 选择确实存在的连线，确认采样域和 USER TAP 未被其他用途占用。 | 时钟域不确定时先查驱动；不能直接猜测自动连接。 |
| 配置 | 读回 debug_cores 里的核名、auto_inserted、探针宽度及 data_depth；按 Debugger 界面核实实际角色和输入流水。 | 多个 profile 同名时用目标 TAP、生成时间及工程关联核对。 |
| 实现 | 重新构建带核工程，比较前后面板所用资源、时序和本轮编程产物。 | 向导配置匹配只交付保存状态，板上是否触发另由采集流程验证。 |

### 决定能否从配置进入实现

核对 Debug Wizard 安装的核和当前 XML 启用的生成源，在实现后的调试信息中比对时钟及探针宽度。仅有旧的调试描述而新实现没有匹配的核时，不能交给 Debugger 当成本轮映像。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
$p = Get-Content -Raw -LiteralPath $profileFile | ConvertFrom-Json
$p.debug_cores | Select-Object name,type,auto_inserted,data_depth,input_pipeline
```

## 执行入口

- [check_probe_readback.py](scripts/check_probe_readback.py)：将一个采样组的计划与读回逐项对比，包括时钟、深度、探针角色/位宽、触发条件及存储预算。
- [check_wizard_core.py](scripts/check_wizard_core.py)：对原生向导 JSON 检查一个 LA 的自动插入标志、深度以及完整探针名称/宽度集合。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_probe_readback.py <采样计划.json> <配置读回.json>
```

## 验收与停止条件

向导 JSON 中的自动插入标志只说明所保存的选项；实际编入位流和触发命中分别核对。

## 本技能示例

用 `$readable-verilog-efinity-netlist-debug-insert 为当前 Efinity 项目 XML中的请求信号建立 Efinity Debugger 调试配置，确认采样时钟、触发位序及本轮实现接受的探针。` 调用。具体输入、正反例和复现命令见[实际探针配置与不匹配反例](examples/workflows.md)。

## 官方文档依据

- [Efinity Debugger Tutorial](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TUTORIALDBG)
