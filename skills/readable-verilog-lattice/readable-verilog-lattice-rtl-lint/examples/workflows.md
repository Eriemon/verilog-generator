# Lattice · 保留原生规则与源位置，检查未处理项

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。以真实 LSE DRC 或 Diamond RTL 规则报告为权威输入。为每条发现保留原始 rule、severity、源码位置及条件，另存归一的审查清单。教学编号只是占位符，不表示某条原厂规则。

- [reviewed.json](reviewed.json)
- [open.json](open.json)

## 正常与失败用例

```shell
python scripts/check_lint_report.py examples/reviewed.json
python scripts/check_lint_report.py examples/open.json
```

第一条返回一个有依据的豁免和空 open 列表；第二条同一发现没有处理结论，应非零退出。若 native scan 未完成，不会把空清单当通过。

## 原生入口操作示例

在 Radiant 使用 LSE 的工程中找到当前综合生成的 `.prj`。从原综合工作目录执行，传入脚本路径、该 `.prj` 及尚未存在的日志路径。如果成功启动但报告无启用规则或被检查的顶层错误，规则检查仍未验收。 [run_lse_drc.py](../scripts/run_lse_drc.py)

```powershell
python $LseCheck $ProjectFile --tool $SynthesisExe --log $NewLog
```

## 回到工程中复验

未加载全部源、规则未启用或流程未完成，应返回证据不足。原生未发现规则违例不代替仿真、CDC 或时序签核。 必须复查原始报告和变更前后的规则设置。不能仅降低严重度、关闭规则或从清单中删除消息来宣称修复。

[检查器](../scripts/check_lint_report.py)。
