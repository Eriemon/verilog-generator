# Efinix Efinity · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 调用与准备

- 调用示例：`$readable-verilog-efinity-ip-configurator 为工程生成单端口同步 ROM，列出生成端口，验证初始化后的前四个字。`
- 在目标工程打开 IP Manager，读出 family 和 device。要通过 Python 查询目录，使用能导入 `ipm_api_service` 的厂商 Python 环境。以下以 Trion 的 T20F256 为器件示例，实际运行应代入工程设置。

```shell
python scripts/list_device_ips.py Trion T20F256
```

- [目录查询脚本](../scripts/list_device_ips.py)按器件返回核标识。目录无结果时先核对器件与环境。目录中有 Block RAM Wrapper 时，进入该核的配置页。

## 在 Efinity 中生成

1. 选择 Single-port ROM，设置 8 位数据和器件允许的深度；前四个地址依次初始化为十六进制 `3C A5 00 FF`。初始化文件按所选核要求的格式保存。从配置页读回地址宽度、时钟使能及可选输出流水级。[Efinix Block RAM Wrapper 官方说明：ROM 模式、初始化与输出流水级](https://www.efinixinc.com/support/ip/bram-wrapper.php)
2. 使用界面的生成功能。自动化工程可使用同一器件的 `IPMDesignAPI` 会话依次调用 `create_ip(module_name, vendor, library, name)`、`config_ip(module_name, configs)`、`validate_ip(module_name)`。核标识取自查询结果，参数名与值取自该核可配置字段；参数验证通过后再调用 `generate_ip(module_name)`。
3. 核对生成消息、工程 `ip` 目录内本次生成的包装模块、初始化文件和仿真模型。核实实例已加入工程；通过 ProjectXML 管理的脚本可先检查 `is_ip_exists`，需要时调用 `add_ip` 并保存。在重开的实例中比对读回配置。

Efinity Python API 的 IP Manager 章节定义 `get_ip_list`、`create_ip`、`config_ip`、`validate_ip` 与 `generate_ip`；用成功的参数验证结果作为生成的前提。[Efinity Python API](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-PYAPI)

## 检查仿真模型与综合源是否选中同一接口

板级工程可能在 XML 中引用公共 RAM RTL，并在模块级仿真脚本中单独编译 RAM 模型。核对两边的模块名、参数、读写时钟和读延迟；如果是工程自带的 HDL 包装，先从源清单查定义，只有由 IP Manager 管理的实例才使用其参数生成入口。

Efinix 的 EVSoC 参考工程在 `ip_info` 里分别记录 `instance_name`、指向 `settings.json` 的配置路径以及 `ip_src_file`。从配置名追到所用 HDL，再与目标器件核对；只恢复生成的 Verilog 不能复现该核的参数。 可在 `Efinix-Inc/evsoc`（`227d817`） 的 `cam_single/Ti60F225_dsi/edge_vision_soc.xml` 核对。

## 案例：核已生成，工程仍读取另一份 RAM 实现

从 ip_info 的实例名和配置路径追到生成 HDL，再看 design_info 中的 design_file。若中间出现 .f 清单，继续检查清单中同名模块所在目录和实际编译次序。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath edge_vision_soc.xml
$p.SelectNodes("//*[local-name()='ip_info']/*[local-name()='ip']") | ForEach-Object { $_.GetAttribute('instance_name'); $_.GetAttribute('path') }
```

- **判断与复验**　在只有一个数据宽度变化的试验中，保留旧 wrapper 的端口表，再读新 wrapper；如果端口变化但顶层展开仍是旧宽度，先查源清单指向，而不是再次调整 IP 参数。
- **交付证据**　交付一份“设置文件 → 生成顶层 → 活动源项 → 父实例”的对应，只有仿真使用的也是该模型时才报告功能验收。

## 运行端口与读数示例

从本技能的 `examples` 目录执行。第一条需 Python 与 pyslang，随后两条使用 Icarus。输入为[参考模块](registered_rom.v)与[自检台](tb_registered_rom.sv)。

```shell
python ../scripts/read_ports.py --top registered_rom registered_rom.v
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp
```

- [端口脚本](../scripts/read_ports.py)应读出 `clk/In/1`、`addr/In/2`、`q/Out/8`。仿真应输出 `ROM_PASS words=4 holds=3`。将顶层名改成不存在的模块，端口读取应非零退出。
- 真实 IP 验收时，用同名薄包装适配厂商端口，将额外地址高位和使能接到核要求的值。用包装、生成模型和器件库替换参考 DUT，再跑同一自检台。保存参数读回及首次失配的地址、数据和读取拍。

## 使用厂商 Python 环境生成任意已确认的 Catalog 实例

1. 在原工程读取 family/device，运行本技能的目录查询脚本，确定 vendor、library 与 core 标识。从对应参数模板保存 JSON 字典；只使用可设置键。如需初始化文件，将路径设为从生成工作目录可解析的位置。
2. 在已配置 IP Manager API 的环境运行 [generate_catalog_ip.py](../scripts/generate_catalog_ip.py)。输出目录须是新路径。以下参数为工程输入占位符：

```text
python scripts/generate_catalog_ip.py --family <family> --device <part> --vendor <vendor> --library <library> --core <core> --module <module> --parameters <config.json> --output <new_dir> --wrapper <relative_wrapper>
```

3. 参数验证失败、输出已存在、缺失或空包装均应失败。脚本输出生成器原文；核对参数读回与实际端口后再通过该工程的 ProjectXML 入口登记，保存并重新打开确认引用。此脚本不修改原有工程。
