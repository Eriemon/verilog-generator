# Lattice · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：同一功能需求在三套工具中怎样落到一套引脚

Diamond 从活动 LDF/implementation 查 LPF 的端口与位置；Radiant 从对应 RDF 的 Implementation/Source 查实际 PDC；iCEcube2 则以目标前端和后端所用 PCF 为准。记录完整料号与封装后，再与原理图做一行一端口的映射。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath board.pdc -Pattern 'ldc_set_location|ldc_set_port' | Select-String 'rst_n'
```

- **判断与复验**　在 Radiant 摄像头工程中，物理位置与 I/O 类型可由两条不同的约束设置。位置已命中但 IO_TYPE 未核对时，电气验收仍未完成。差分端口还应单列 P/N 两侧与所属 bank。
- **交付证据**　交付时对每个端口注明软件、实施目标、逻辑方向、封装点和电平依据。

## 从需求形成规格

1. 从原理图和活动工程读回器件、封装、时钟源及 I/O 电平。把硬件依据与用户确认的端口方向、位宽、复位及采样条件分别写入规格。
2. 用[单时钟规格样例](design_spec.json)表达一个上升沿读地址的四字 ROM。期望输出在边沿后更新，两个上升沿之间保持。示例中的 10 ns 只用于该演练；把未确认的板级信息写入 `open_questions`。
3. 在本技能的 `examples` 目录运行[规格核对脚本](../scripts/check_design_spec.py)。第一条仅需 Python，第二条另需 pyslang 与[实际顶层](registered_rom.v)。

```shell
python ../scripts/check_design_spec.py design_spec.json
python ../scripts/check_design_spec.py design_spec.json registered_rom.v
```

验收：两次均应返回 `spec_ok: true`，只有第二次应有 `rtl_checked: true`。把规格内 `q.bits` 改成 7，第二次应列出真实位宽 8 并非零退出。交付规格、端口对照和仍缺少的硬件依据。
