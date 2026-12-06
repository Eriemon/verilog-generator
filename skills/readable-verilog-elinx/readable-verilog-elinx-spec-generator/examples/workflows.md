# 中科亿海微 eLinx · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：交付时延与完整帧吞吐是两项验收

将短报文、长报文和多通道并发分别定义输入量及完成条件。例如 3 个指定报文全部收到可验证载荷；若还需验证持续吞吐，另定窗口长度、注入数、交付数和允许丢失数。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath delivery.log -Pattern 'injected|delivered|FAIL|PASS'
```

- **判断与复验**　逐字节对照的起止位置必须一致，不能把只验证前缀的短用例当作长帧验证。为每个用例记录使用 RTL 还是综合网表，以及是否启用了旁路。
- **交付证据**　规格中的每项性能数字要关联测试条件，未运行的负载项保留待验证状态。

## 可运行示例：从读数要求到 RTL 接口

- 输入来自`examples`中的 `design_spec.json` 和 `registered_rom.v`。要求为上升沿读取 4 个字，地址宽 2 位、输出宽 8 位，周期 10 ns。板级部署时另附器件、封装、时钟来源及管脚依据。
- 使用 [check_design_spec.py](../scripts/check_design_spec.py)。按下列命令读取实际顶层端口并逐项对比。仅有自然语言需求时，按示例 JSON 写出草案，并在 `open_questions` 列出待决项。第一条命令检查草案本身，第二条增加实际 RTL 端口比对。

```shell
python ../scripts/check_design_spec.py design_spec.json
python ../scripts/check_design_spec.py design_spec.json registered_rom.v
```

| 核对项 | 预期与处置 |
|---|---|
| 完整示例 | 退出 0，返回 `spec_ok: true` 和空的 `issues`；只有第二条命令会报告 `rtl_checked: true`。再从自检台核对列出的读数和边沿。 |
| 负例 | 在工作副本中将规格内 `q.bits` 从 8 改为 7。重跑应返回非零，差异同时显示 7 与真实的 8。 |
| 缺板级事实 | 将缺项写入 `open_questions` 并保留原始需求；实际部署的器件或时钟依据补齐前不签收板级规格。 |

## 将接口正确性和吞吐验收分开

有并行通道或串行接收引擎的设计，除报文内容外还要写明通道数量、每通道负载、持续时间和允许丢失量。少量事务逐字节一致，只能验收所覆盖的功能；满载交付率需要另一组计数和测试条件。
