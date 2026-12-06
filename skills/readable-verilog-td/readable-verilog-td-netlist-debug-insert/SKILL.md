---
name: readable-verilog-td-netlist-debug-insert
description: Configure ChipWatcher probes on an Anlogic TangDynasty netlist and verify the sampling clock, capture depth and trigger signals.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 网表调试探针配置与验证

在 TD 支持的网表阶段用 ChipWatcher 配置片上采样，并核实配置所对应的实现。

## 输入与适用范围

需要器件、活动综合结果、要观测的层次与位段、采样域、深度、触发规则及剩余片上存储。若只有源信号名，先从驱动寄存器定位现存网。

## 工程操作

1. 在 ChipWatcher 选用当前网表，找到可用节点和采样时钟。按域拆分采集，逐位确认总线宽度；被合并或优化的位记录为缺口。
2. 分别配置采集与触发、采样窗口及触发位置。保存并重开 CWC，核对已启用的实例、对应器件、采样边沿、深度及 BIT/BID 引用。
3. 配置变更后若要求实现，重新编译并核对本轮资源、时序和位流；需要采集时再在匹配的配置与位流下设置触发并保存波形。

## 在 ChipWatcher 中保存可重复定位的位图

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 选网 | 从本次综合结果反查目标寄存器及实际网名；分开记录采样域、位方向和触发条件。 | 网被折叠时保留原始层次与不可选位；不同域分别采样。 |
| 存储 | 核对采集使能、深度、窗口与触发位置；以本轮可用存储块类型检查工具估算，并考虑已经被用户逻辑占用的部分。 | 只出现在触发集合中的信号不属于采集位数，不能据此解释波形。 |
| 确认插入 | 重开 CWC 查启用的实例与 BIT/BID 关联，按目标重新实现并记录资源和时序变化。 | 只读到 config 或历史 sample_num 时，只能报告配置；现场波形由单独的板上采集流程取得。 |

### 决定能否从配置进入实现

对照工程、CWC 单元与当前网表，逐位读回 trigger 和 data 的顺序，尤其注意同名但方向相反的切片。随后将生成的 BIT 与调试描述绑定到同一运行目录，验收时分别记录配置一致性和实现状态。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$c = Get-Content -Raw -LiteralPath $cwcFile
$c.chipwatcher.instance | Where-Object enabled -eq 'yes' | ForEach-Object { $_.clock; $_.config }
```

## 执行入口

- [check_probe_readback.py](scripts/check_probe_readback.py)：将一个采样组的计划与读回逐项对比，包括时钟、深度、探针角色/位宽、触发条件及存储预算。
- [check_chipwatcher_unit.py](scripts/check_chipwatcher_unit.py)：从具名 CWC 实例读取启用状态、实际时钟/边沿、深度和配套位流引用。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_probe_readback.py <采样计划.json> <配置读回.json>
```

## 验收与停止条件

交付实际节点表及资源读回，分别记录保存、实现和板上采集状态。历史采样条目只作为历史记录。

## 本技能示例

用 `$readable-verilog-td-netlist-debug-insert 为当前 .al 工程中的请求信号建立 ChipWatcher 调试配置，确认采样时钟、触发位序及本轮实现接受的探针。` 调用。具体输入、正反例和复现命令见[实际探针配置与不匹配反例](examples/workflows.md)。

## 官方文档依据

- [安路 ChipWatcher FAQ](https://tech.anlogic.com/Cn/Index/index/p/2/cate/32/cates/44.html)
- [SWUG111 调试工具使用指南入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG111)
