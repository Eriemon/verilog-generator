---
name: readable-verilog-efinity-ip-configurator
description: Select, configure, generate and register an Efinity IP Manager instance. Check native parameter validation, generated files and the IP used by the fabric design.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · IP 选择、配置与生成

在 Efinity IP Manager 中选择、参数化并注册一个 IP，使实际工程使用本次生成的实例。

## 输入与适用范围

从工程 XML 取得 family、device、fabric 顶层和工程根目录。确认目标实例是新建、修改还是重新生成，并列出所需综合和仿真产物。

## 工程操作

1. 用 IP Manager 或 get_ip_list 查询器件支持的 vendor/library/name；模型标识、实例名和生成的顶层是三个不同字段。新实例用 create_ip，已有实例优先从工程中保存的配置恢复。
2. 根据该核可用属性调用 config_ip，检查 validate_ip 的有效标志及诊断，通过后调用 generate_ip。错误返回或缺少本次生成文件时保留原始状态，不提前登记为可用。
3. 在工程的 IP 信息和有效设计源中核对实例、设置及包装。需要注册时先用 ProjectXML.is_ip_exists 判断，再 add_ip、保存并重开项目。按实际生成清单编译；避免将同一模块通过两条路径重复加入。

## 从原生 Catalog 到工程实际绑定

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 发现 | 以工程器件查询当前 Catalog，区分 vendor/library/name、实例名及 HDL 模块名；从参数模板读取合法键和值。 | 目录未命中时核对 family/device，不退回任意器件的类似核。 |
| 生成 | validate_ip 通过后才 generate_ip；在新的生成目录核对原生消息、保存设置及预期包装。 | 生成后即使有残留文件，也不能覆盖原生失败返回或缺失配置。 |
| 注册 | 核对 ProjectXML 中实例是否已经存在，再选择 add_ip、保存并重开；对子设计 filelist 继续追到 HDL。 | 注册多次或活动清单读到旧模块时，先修唯一引用，再测试数据端口。 |

### 如何证明改的是正确实例

读取当前实例允许的参数和关联约束；提交参数后重新生成包装，比较新生成目录与 XML 中启用的源。涉及接口硬块时，额外核对 Interface Designer 导出的引脚、时钟及复位方向。

## 执行入口

- [generate_catalog_ip.py](scripts/generate_catalog_ip.py)：用厂商 Python API 在新目录创建/配置单个 IP，调用原生验证和生成并要求出现指定的新包装；工程注册仍需独立读回。
- [list_device_ips.py](scripts/list_device_ips.py)：在厂商 Python 环境中按 family 和 device 查询当前目录。
- [read_ports.py](scripts/read_ports.py)：从可展开的 Verilog 及依赖读取所选顶层的真实端口，仅核对接口。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/generate_catalog_ip.py --family <系列> --device <器件> --vendor <核供应商> --library <库> --core <核名> --module <实例> --parameters <属性.json> --output <新目录> --wrapper <相对包装路径>
```

## 验收与停止条件

分别交付配置读回、重新打开的工程关联、生成声明及用户所需测试。对只有端口解析结果的任务，结论限于接口。

## 本技能示例

用 `$readable-verilog-efinity-ip-configurator 读回IP Manager 实例现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。具体输入、正反例和复现命令见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [Efinix Block RAM Wrapper 官方说明：ROM 模式、初始化与输出流水级](https://www.efinixinc.com/support/ip/bram-wrapper.php)
- [Efinity Python API](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-PYAPI)
