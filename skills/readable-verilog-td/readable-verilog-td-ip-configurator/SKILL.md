---
name: readable-verilog-td-ip-configurator
description: Select, configure or regenerate a TangDynasty IP instance for the target device. Check the saved IPC, generated files, ports and parent design binding.
metadata:
  version: "v1.0.0"
---

# 安路 TD · IP 选择、配置与生成

在 TD 中新建、修改或重新生成一个 IP，并把保存的实例接入使用它的工程。

## 输入与适用范围

从活动 .al 取得器件与封装；确定 IP 类型、实例名、调用方接口、时钟/复位、延迟，以及本次需要综合源、仿真模型还是两者。

## 工程操作

1. 新建时在 IP Catalog 按目标器件选择模型；修改时打开原 .ipc，先记录原参数；仅需重生成时直接复用已确认的描述与外部输入。
2. 在配置页核对参数联动和固定项，再生成并重开 .ipc。时钟核核对频率、相位和 locked；存储核核对模式、端口组织和初始化；总线接口核核对握手、方向与复位。
3. 从生成声明读取端口，把实际综合文件纳入活动源集，仿真模型和器件库进入仿真源集。查上层例化是否仍绑定旧模块或重复定义。

## 从目录模型到父工程实例

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 选择核 | 先从器件与封装定位 IP Catalog；新建、修改原 IPC、恢复生成件分别保存初始配置与期望差异。 | 同名模型若目标族不同，停止生成，先确认模型身份。 |
| 生成前后 | 按时钟、可选端口、模式及数据布局读回；外部数据的解析目录从本核生成流取得。对时钟核还查输出与锁定连接，对存储核查寄存级与初始化开关。 | 要求值与保存值不同，保留两个值和工具诊断；只改一个条件复验。 |
| 集成点 | 打开生成的声明，以活动 .al 的设计源为准逐项检查父实例连接；另按模型清单准备仿真库。 | 包装存在但未读入属于工程登记问题；已展开而有效拍不对，转向功能模型与时序契约。 |

### 如何证明改的是正确实例

把 IPC 的已保存选项与新包装的地址位宽、数据位宽和输出寄存器逐项比较。若保存值已变而声明未变，核对 TD 是否仍从旧生成目录取源；对改变延迟但不改变声明的选项，检查读有效的周期。

## 执行入口

- [read_ports.py](scripts/read_ports.py)：从可展开的 Verilog 及依赖读取所选顶层的真实端口，仅核对接口。
- [check_bram_geometry.py](scripts/check_bram_geometry.py)：仅用于 BramConfig 的 A 口器件/深度/宽度读回，其他核用其实际配置表。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/read_ports.py --top <生成模块名> <包装文件> [依赖文件 ...]
```

## 验收与停止条件

返回实例、请求值与读回值、生成清单和父实例展开结果。生成成功而功能用例未执行时，只记录生成和绑定状态。

## 本技能示例

用 `$readable-verilog-td-ip-configurator 读回IPC现有参数，按需求调整位宽；生成后核对端口及父实例绑定，保留变更前后的参数差异。` 调用。具体输入、正反例和复现命令见[参数读回、生成和接口验证](examples/workflows.md)。

## 官方文档依据

- [SWUG118 IP Catalog Tools User Guide 入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG118)
