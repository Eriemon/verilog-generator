# 京微齐力 Fuxi · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：板上 PLL 工程仿真没有时钟，先定位未绑定层

用 project 的 topModule 找出父模块，沿 clkin0 → PLL 包装 → 原语输出 → 用户寄存器找出第一个未翻转的节点。如果参考时钟为已知、输出为 X，先查 transcript 中缺少的模型和复位，而不是先调等待周期。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath transcript -Pattern 'unbound|not found|pll_detector|PLL_TOP|ROM_FAIL' -Context 1,2
```

- **判断与复验**　行为替身可用于只验证下游握手，但应把替身名称、驱动时钟和锁定假设写入结果。回到原生模型后重放同一组边沿；首次有效数据之前的无效拍不计为已验收事务。
- **交付证据**　分开报告参考 RTL 已测、生成 IP 已绑定及锁定行为已验证的范围。

## 复现与验收

1. 准备 DUT、testbench、IP 模型、库映射、初始化文件和停止条件。先检查工程选中的仿真阶段及测试顶层，再从本轮 transcript 区分编译、展开和运行错误。
2. 单独复制本技能，本地安装 Python 与 PATH 上的 Icarus，在 `examples` 目录调用[仿真驱动](../scripts/run_simulation.py)：

```shell
python ../scripts/run_simulation.py --top tb_registered_rom --pass-line "ROM_PASS words=4 holds=3" registered_rom.v tb_registered_rom.sv
```

3. [自检台](tb_registered_rom.sv)在下降沿更换地址，先检查旧值保持，再在上升沿更新后比较新值。预期四个地址与三次保持检查全部完成，编译与运行均返回零。
4. 在工作副本把[地址 1 的数据](registered_rom.v)由 A5 改成 A4。预期非零退出、首错报告地址 1 及期望/实测值。运行厂商流程时保留实际加载的模型、时钟单位、退出状态与终止行；只有波形时记录已观察现象。
