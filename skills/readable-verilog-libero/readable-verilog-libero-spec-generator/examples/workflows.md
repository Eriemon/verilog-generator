# Microchip Libero SoC · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：SDC 已导入，目标工具未必会使用它

在官方 SmartTime all_inputs 工程中，先建 hierarchy、set_root，再用 organize_tool_files 将 SDC 与 VERIFYTIMING 关联。规格中分别登记当前实现根、目标系列及“需要哪一阶段采用这份约束”。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath libero.tcl -Pattern 'import_files|build_design_hierarchy|set_root|organize_tool_files' -Context 0,1
```

- **判断与复验**　对输入和双向端口区分数据、时钟、复位与非同步控制。all_inputs 的集合可能比需求覆盖的端口更多；如果只有部分端口共享外部延迟预算，应先列出端口和参考时钟，再确定约束对象。
- **交付证据**　交付端口角色、外设给出的延迟依据以及阶段关联表，不能只交文件名。

## 从需求形成规格

1. 从原理图和活动工程读回器件、封装、时钟源及 I/O 电平。把硬件依据与用户确认的端口方向、位宽、复位及采样条件分别写入规格。
2. 用[单时钟规格样例](design_spec.json)表达一个上升沿读地址的四字 ROM。期望输出在边沿后更新，两个上升沿之间保持。示例中的 10 ns 只用于该演练；把未确认的板级信息写入 `open_questions`。
3. 在本技能的 `examples` 目录运行[规格核对脚本](../scripts/check_design_spec.py)。第一条仅需 Python，第二条另需 pyslang 与[实际顶层](registered_rom.v)。

```shell
python ../scripts/check_design_spec.py design_spec.json
python ../scripts/check_design_spec.py design_spec.json registered_rom.v
```

验收：两次均应返回 `spec_ok: true`，只有第二次应有 `rtl_checked: true`。把规格内 `q.bits` 改成 7，第二次应列出真实位宽 8 并非零退出。交付规格、端口对照和仍缺少的硬件依据。
