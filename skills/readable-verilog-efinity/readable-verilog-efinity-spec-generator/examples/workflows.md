# Efinix Efinity · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 如何形成规格

1. 从项目设置读回具体器件与工程采用的设计流程。将 fabric 顶层端口和板级连接分别登记。对于由 Interface Designer 管理的 GPIO 或 PLL，从逻辑侧端口追到接口配置，再由封装与原理图核对引脚。
2. 明确哪个边沿锁存地址、输出对应哪一次地址采样、上升沿之间是否保持。把板上振荡频率、PLL 输出和 SDC 时钟分别记录，区分来源。不能确定的条件填入 `open_questions`。
3. 把确认的端口与行为写成[规格 JSON](design_spec.json)。本例是一位时钟输入、两位地址输入和八位数据输出，采用单时钟。多时钟项目需要补充各域及跨域接口契约。

工程、逻辑设计和器件接口的配置边界可查 Efinity Software User Guide；实际芯片与封装以当前工程选择为准。[Efinity Software User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE)

## 用工程 XML 核对设计顶层和逻辑文件

已有工程可从 XML 的 `top_module` 取逻辑顶层，再按每个 `design_file` 相对工程文件解析路径。硬件接口另查同一设计的 `.peri.xml` 或工程选定的统一流程输入；当设计源在 `../rtl`、存储模块在另一棵 IP 目录时，两者都应进入清单。

## 顶层同名时，将规格绑定到实际器件

[工程 XML 片段](fabric_inputs.xml)只保留器件与 fabric 顶层等字段。在技能目录执行[器件与顶层对照](../scripts/check_project_target.py)：

```shell
python scripts/check_project_target.py examples/fabric_inputs.xml --device Ti60F225 --top registered_rom
python scripts/check_project_target.py examples/fabric_inputs.xml --device Ti180J484 --top registered_rom
```

第一条输出 `saved` 中的系列、器件、顶层并匹配；第二条只报 `device` 不符。遇到这种结果，先确认板卡和工程目录，不能通过修改 RTL 规格里的位宽来消除器件差异。匹配仅说明 XML 目标正确，仍应查接口和时钟。示例字段取自 Efinix EVSoC 提交 `227d817` 的 Ti60 工程，命名空间 URI 在该处是 XML 标识符。

## 独立演练

在本技能的 `examples` 目录执行。第一条只用 Python 标准库检查草案。第二条用 pyslang 展开[实际 RTL](registered_rom.v)，由[本技能脚本](../scripts/check_design_spec.py)比对方向和位宽。

```shell
python ../scripts/check_design_spec.py design_spec.json
python ../scripts/check_design_spec.py design_spec.json registered_rom.v
```

- 两次都应退出 0 并报告 `spec_ok: true`。第二次还应有 `rtl_checked: true`。把规格内 `q.bits` 改成 7，第二次应退出非零并同时列出 7 和 8。
- 交付规格、端口差异和仍待确认的板级条件。端口匹配不验证时序或封装引脚。
