# Lattice · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：重建到了布线，客户要求的可编程文件还没有产生

Diamond/Radiant 的 PAR 阶段和 Export 阶段有不同产物。查实际 implementation 的输出目录与执行过的任务，再按器件检查 Bitgen 或 Jedecgen；不要从旧目录拣一个同名文件。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath build.tcl -Pattern 'prj_run|run_sbt_backend_auto|Bitgen|Jedecgen'
```

- **判断与复验**　iCEcube2 则先查 EDIF、PCF、时序约束与器件封装组合，再查 router 和 bitmap 两个输出目录。若只有 .edf，应将问题定位在交接或后端；已经出现新位流而外层交付文件缺失，则查复制或导出步骤。
- **交付证据**　在结论中用一行列清工具、目标阶段、原始结果位置和最终交付文件的摘要。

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
