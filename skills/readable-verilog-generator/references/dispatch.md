# 调度完整设计任务

规格讨论先确认实现目标，再确认模块接口。草稿能识别端口时，`interface_review` 列出已知项和未解析的位宽；`await_confirmation` 返回各模块的接口、参数合同和每个端口的默认展开位数。总技能应向用户展示接口表、波形与关键选择，收到对当前版本的明确确认后再传 --confirm。

接口需求可在首次 dispatch 时显式传 `--protocol I2C`；桥接任务重复传参。规格形成后从每个模块的 bus_interfaces 继续安排 bus 协作，未指定接口的普通设计保持既有流程。最终发布的三份规格路径见 `manuals.final_spec` 与 reports/delivery.json。

`next_skill` 保留主责入口，`active_skills` 同时给出各技能的 lead/support 角色及当前具体任务。例如规格讨论时 spec 主责、workspace 管版本与波形路径、model 检查场景可判定性；生成阶段 generate 写 RTL、verify 准备独立激励、workspace 管源位置；出版阶段 manual 主责、spec 与 verify 分别核对功能和验证证据、workspace 查文档镜像。这是允许协作的分工，执行进度取实际回执。确认规格、冻结 golden 和验证最终源码的先后关系保留。

使用套件解释器，以 `python -m verilog_generator dispatch --work-dir <工程根>` 推进。新工程自动初始化固定目录。输入为 `docs/spec/spec.json` 与 `model/model.py`；设计、IP 和 TB 文件通过参数提供，支持多个源文件与 `-I`。旧工程根的 spec.json/model.py 可继续使用。新设计默认先确认 spec，验证后出版规格书和最终源码设计手册。仅当用户明确要求省略最终文档时传 `--design-only`；`design_verified` 退出 0。完整任务先管理工作区，再确认规格、建模、生成或编辑、排版、审查、验证，最后编写和出版手册。

| status | 下一步 |
| --- | --- |
| organize_workspace | workspace 列出目录或源清单冲突。核对路径，需要迁移既有源码时先确认。 |
| draft / revise | 用 spec 子技能补规格，向用户说明具体缺项或反例。 |
| render_waveform | WaveJSON 已生成，SVG 尚未渲染。恢复本地 WaveDrom CLI 后重新调度，再展示时序图讨论。 |
| await_confirmation | 展示 `documents` 中 Markdown、波形与检查点。用户明确同意后带 `--confirm <revision>` 重跑，用户无需抄写哈希。 |
| write_model / repair_model | 用 model 子技能编写或修复独立参考模型。缺少可判定行为时返回具体 `spec_question`。 |
| write_rtl | 用 generate 写 RTL，现有设计由 edit 修改。将每个设计文件通过 `--source` 传回。 |
| select_sources | 已有设计文件时由 workspace 核对本次顶层实际使用的 rtl/ip 源顺序，再带 `--source` 推进；行为修改交 edit。 |
| inspect_format | format 子技能核对预览并应用安全改动。候选损伤作者布局时保留原件，以 `--keep-layout "具体原因"` 返回。 |
| repair_interface | edit 按已确认的端口与参数契约修源码，再提交同一源清单。 |
| diagnose_structure | debug 核实设计或 TB 的编译/展开错误及静态审查诊断，结合直接语句和父实例绑定判断修复范围。 |
| write_testbench | verify 按 spec 中的同一输入和采样时刻驱动 DUT。 |
| diagnose_simulation / diagnose_mismatch | debug 读取 `diagnosis`、仿真现场或首个失配拍。核对直接赋值及父实例实参/驱动；多个实例有歧义时根据波形选择具体实例。再交 edit、verify、model 或 spec。已有综合日志可直接调用 debug。 |
| design_verified | 设计验收完成，交付源码和 reports/verification.json。 |
| write_manuals | RTL 对拍已通过。manual 读取 manuals.files，按源码镜像路径补齐或更新说明，完成复现审阅。 |
| export_manuals | manual 处理资源链接、Word/LibreOffice 或导出失败，保留原有交付，修复后重跑。 |
| complete | 汇报验证证据、逐源码说明及最终 spec/manual 的 PDF、DOC、Markdown 和回执路径。 |

任何阶段发现规格矛盾，都可执行 `dispatch --work-dir <目录> --reopen "场景、拍号、两个可能结果"`。调度器撤销当前确认；同版无法继续验收，必须修订 spec 并重新确认。模型主动报告规格问题时自动走同一路径。规格及模型版本来自文件内容摘要。标准工作区的 docs/spec/revisions/、reports/workflow/ 和 model/golden/ 分别保存讨论稿、确认/调度记录及 golden；旧工程沿用 .readable-verilog/；仅在规格、模型及完整声明的依赖均未变时复用已校验 golden。中断时仅在确认无调度进程后清理遗留的 `.dispatch-lock`。

Windows 或 Linux 上重试出版时，用原命令重进。对自包含仿真，调度器校验验证回执摘要、规格、模型 golden、源文件内容与顺序、顶层和自检标记，一致时直接处理手册。含外部依赖或旧回执无法证明一致时重新验证。默认 CLI 返回摘要和完整报告路径；需要完整 JSON 时传 `--full-report`。

对拍时逐条输出 `RVG_TRACE {"case":"hold","cycle":0,"outputs":{"q":0}}`，场景和拍序与规格一致。最终命令例如：

```powershell
& $py -m verilog_generator dispatch --work-dir $work --source $rtl --testbench $tb --top $tbTop --pass-marker CHECK_PASS --fail-marker CHECK_FAIL
```

对有完成/失败标记的 TB 显式传入两个标记。完整调度退出 0 表示对拍通过且两个最终手册和逐文件说明均已发布；1 表示需要继续处理 `status`；2 表示调用或运行环境错误。独立 verify 和 run-workflow 返回各自的技术验收结果。最终文档位置见 reports/delivery.json。

首轮由规格主责确认实现目标。已知目标可用 `init-spec --target fpga|asic|simulation --module <名字> --out <规格路径>` 建草稿。dispatch 从工程规格读取并返回 implementation_target。旧规格缺少 kind 时保留原文件，待补全后再展示确认。更换目标或器件会改变规格摘要，触发新一轮确认。

任务目标用 --goal 登记为可验收的具体交付，工程根的标准产物为 reports/workflow/task.json 和 last-run.json（旧布局用 .readable-verilog）。前者保留目标、交付范围和首次指定的协议，后者给出阶段、当前分派及宿主动作。续跑省略这些参数即可复用；已选择 design-only 的任务恢复完整交付时传 --with-manuals。新设计无需此参数。省略全部源清单和仿真选项时复用上次明确传入的一整组调用，重新检查文件归属。传入新清单或仿真选项时按整组替换。变更目标后重新展示规格并确认，模型与验证重新取证。宿主实际控制见[宿主 Goal](host-goal.md)。

首次及交付范围变化时，CLI 摘要含完整 stages；普通续跑只回传当前阶段与终点，完整清单保存在 last-run.json，也可传 --full-report。next_action 中 argv_template / resume_argv_template 需要填写真实模块、参数或文件；argv_after_approval 仅在用户确认后执行。草稿问题按 draft_issues 的字段路径修正，已有草稿原位更新。

执行 next_skill 前按 entry 打开本套件对应 SKILL.md；同一阶段只做 when 已成立的协作任务，交回 handoff_to 汇总。例：generate 写实现时 verify 可从同版 spec/golden 写 TB，但实际编译须等源清单、排版和静态审查完成。
