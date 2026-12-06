# Microchip Libero SoC · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：设计根正确，预综合仿真却选中了另一测试根

记录 Design Hierarchy 的设计根，再从实际模拟器日志记录测试顶层及 DUT 的层次路径。预综合使用的 SmartDesign 包装和 IP 仿真源与后布局结构网表分开列出。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath transcript -Pattern 'Loading|unresolved|SDF|PASS|FAIL' -Context 0,1
```

- **判断与复验**　若 HDL 编译完毕而初始化过程从不结束，先查复位和组件初始化模型的完成事件。记录第一个等待条件，在限制时间内未满足时报告超时；不要用无限增长的固定延时掩盖缺失模型。
- **交付证据**　交付所选根、用例结束条件和首个失败阶段。时序仿真还需标明成功加载的延迟文件和实例范围。

## 复现与验收

1. 准备 DUT、testbench、IP 模型、库映射、初始化文件和停止条件。先检查工程选中的仿真阶段及测试顶层，再从本轮 transcript 区分编译、展开和运行错误。
2. 单独复制本技能，本地安装 Python 与 PATH 上的 Icarus，在 `examples` 目录调用[仿真驱动](../scripts/run_simulation.py)：

```shell
python ../scripts/run_simulation.py --top tb_registered_rom --pass-line "ROM_PASS words=4 holds=3" registered_rom.v tb_registered_rom.sv
```

3. [自检台](tb_registered_rom.sv)在下降沿更换地址，先检查旧值保持，再在上升沿更新后比较新值。预期四个地址与三次保持检查全部完成，编译与运行均返回零。
4. 在工作副本把[地址 1 的数据](registered_rom.v)由 A5 改成 A4。预期非零退出、首错报告地址 1 及期望/实测值。运行厂商流程时保留实际加载的模型、时钟单位、退出状态与终止行；只有波形时记录已观察现象。
