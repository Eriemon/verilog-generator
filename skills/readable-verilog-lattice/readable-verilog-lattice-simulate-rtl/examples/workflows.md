# Lattice · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：RTL 能运行，网表仿真却停在库绑定或时序标注

在 Diamond/Radiant 向导中确认选择的仿真阶段、顶层和器件库，逐项记录新生成的结构网表；在 iCEcube2 区分综合输入与 P&R 后端的仿真网表。编译 testbench 成功时仍须核对实际载入的 DUT。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath transcript -Pattern 'Loading|not found|SDF|ROM_FAIL|ROM_PASS' -Context 0,1
```

- **判断与复验**　若行为仿真有输出而结构网表输出全 X，先查原语库与复位。若仅时序仿真失败，再核对 SDF 的实例路径、时间单位及标注范围。用同一笔地址读取对比，定位分叉在哪个阶段。
- **交付证据**　列出最后完成阶段和第一条有效失配。只有到达自检终止行才记录功能通过。

## 复现与验收

1. 准备 DUT、testbench、IP 模型、库映射、初始化文件和停止条件。先检查工程选中的仿真阶段及测试顶层，再从本轮 transcript 区分编译、展开和运行错误。
2. 单独复制本技能，本地安装 Python 与 PATH 上的 Icarus，在 `examples` 目录调用[仿真驱动](../scripts/run_simulation.py)：

```shell
python ../scripts/run_simulation.py --top tb_registered_rom --pass-line "ROM_PASS words=4 holds=3" registered_rom.v tb_registered_rom.sv
```

3. [自检台](tb_registered_rom.sv)在下降沿更换地址，先检查旧值保持，再在上升沿更新后比较新值。预期四个地址与三次保持检查全部完成，编译与运行均返回零。
4. 在工作副本把[地址 1 的数据](registered_rom.v)由 A5 改成 A4。预期非零退出、首错报告地址 1 及期望/实测值。运行厂商流程时保留实际加载的模型、时钟单位、退出状态与终止行；只有波形时记录已观察现象。
