# 京微齐力 Fuxi · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：重建同名 ACF，硬件行为却与基准不同

对比 HPR 的完整 device、topModule、project-parameters 中的分析角及 bg 阶段选项。将 top.aoc 的电气配置、top.sdc 的时钟和生成的 PLL 包装分别作为输入归档。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath project.hpr
$p.AgateProject.'project-parameters'.param; $p.AgateProject.'command-args'
```

- **判断与复验**　两份工程都包含 top.v 时，不要仅按文件名去重；按 PRJ_DIR 展开后核对实际内容和文件顺序。若 .acf 产生但拟交付的格式不同，将码流生成和格式转换两份日志分开。
- **交付证据**　先报告输入等价性，再核对综合、实现和最终新产物；未获准编程时不通过写板验证重建。

## 在两份工作目录中验证

1. 收集顶层、器件、策略、工具入口、相对路径基准、源文件顺序、约束、IP 配置与初始化数据。对无法从源码生成的网表注明来源和使用阶段。只从这些输入恢复工程。
2. 演练时在本技能的 `examples` 目录下建立空的 `baseline` 和 `rebuilt`。分别复制 `registered_rom.v`、`tb_registered_rom.sv` 和 `clock.sdc`，从各自目录独立运行：

```shell
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp > simulation.txt
```

3. 核对两次状态和终止行 `ROM_PASS words=4 holds=3`。返回 `examples`，用[清单](rebuild-files.json)和[比较脚本](../scripts/compare_rebuild.py)逐项比较：

```shell
python ../scripts/compare_rebuild.py rebuild-files.json baseline rebuilt
```

4. 输出应为 `files_match: true`，并列出每个受控输入和确定性结果的摘要。删除一份输出时应报告缺件。真实工程另比对实际器件、顶层、约束覆盖、资源与时序；时间戳或种子引起的字节差异应单列。
