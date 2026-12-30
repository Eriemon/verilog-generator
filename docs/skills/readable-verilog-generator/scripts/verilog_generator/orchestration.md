# 交付目标、阶段编排和宿主回读

`synthesize_external` 与外部仿真沿用相同的工程交接字段。功能对拍可以通过，综合验收仍在进行。此动作保留 verify 主责、实际输入和 golden，跳过自动续跑命令。只有已经达到本次交付终态且 `passed` 为真时，`attach_plan` 才会请求完成宿主目标。

`_stage_action` 对 `verify_external` 交出指定工具及位置、源顺序、TB、顶层、搜索目录、标记和 golden 路径。由宿主在指定工具环境运行并核对日志，避免用相同的内置命令循环重试。此时验证仍在进行，不能建议完成宿主目标。轨迹格式和采样连接错误都交 `repair_trace`，原因由调度器提供。

prepare_spec 直接使用 init-spec 回执中的 authoring 和已创建的草稿。它指向共用初值、稀疏场景、独立检查点及按场景选信号作图的公开格式，避免逐拍数据被重复撰写。

prepare_spec 将寄存器写入职责、握手取数拍和端口拼写的核对放在提交之前。next_action 在正式送审时直接返回展示动作，避免将文件创建、协议改名等起草指令追加到当前版本的提问里。

select_spec_questions 返回两条用途明确的命令。有实质取舍时在 argv_template 中填写题干和候选答案；范围及验收已给全时直接执行 argv_if_scope_known。后者复用 dispatch 记录的目标，并提供一个确认按钮和自填入口。两条命令都先返回问答，正式批准仍绑定后续生成的规格正文。

`_stage_action` 在范围答复后交出创建命令和编辑路径。草稿校验失败沿用同一路径，按场景、拍号或字段局部修复。选择 RTL 时仅在候选唯一时将其工程绝对路径填入续跑模板，多源工程由宿主按编译顺序选择。写 TB 的动作携带已确认的场景文件、DUT 名、输出端口、轨迹行格式和续跑参数。

select_spec_questions 的命令模板分别传题干与答案，宿主可以直接在首次 dispatch 提供选题。prepare_spec 要求用共享初值和变化拍缩减长激励，并先以一个实际事务核对宽总线的位段及掩码。

范围问题回答后的 prepare_spec 交接直接提示 C_XXXX 公开参数命名，并要求参数默认表达式、位宽、覆盖和后续 RTL 绑定使用相同拼写。

DSH 规格问题批次的 next_action 指向原生 verilog_confirm_spec；通用工具无法完成该批次回执。prepare_spec 中给出原位起草、变化拍激励、独立检查点和 resume_after_work，供宿主在真实答复后继续，无需先实现一个逐拍模型。

`_stage_action` 将 classify 加入 rtl-implement/edit 的必读技能，与 compact 和 workspace 一同交接。`document_always` 要求编辑主责按缺注释的位置说明每个过程的硬件作用，随后按原源清单复查。

`await_confirmation` 的两类宿主交接都携带 spec_files。先在对话中提供当前版本每份模块规格的文件或链接，再等待用户决定；DSH 通过原生 Markdown 审阅卡呈现正文。简报模式保留同一文件清单。

DSH 绑定任务的 ask_user 动作携带 verilog_confirm_spec 并要求等待。repair_trace 动作指向具体轨迹错误并要求修 TB，同时加载代码与工作区技能。正式规格阶段只返回展示信息与宿主工具入口；肯定答复后由工具返回当前 revision 的续跑参数。独立 CLI 仍由调用者在取得用户确认后传 --confirm。

`next_action` 在规格、生成、编辑阶段检查 bus_contracts，有协议依据时在当前动作及回复后的起草动作补入 bus 必读入口。无协议依据时提供定义总线端口时装载的条件入口。

`select_spec_questions` 提供宿主选题入口和可重复传参的命令。`await_spec_answers` 返回含所有具体问题的 ask_user，并在用户回复后提示填写规格、清除本次待答问题。首轮 `ask_user` 带 `wait_for_user_reply`；`after_user_reply` 保存 prepare_spec、入口及续跑命令。宿主在原对话结束当前操作，取得用户确认或修正后才起草。正式 `await_confirmation` 也返回等待标志，收到对当前版的明确同意才可执行 `argv_after_approval`。

`prepare_spec` 的最小命令只需模块名与文件路径。宿主按任务筛选问题，用可选参数写入已知平台、语言或软件；已有草稿的 tool_fields 触发 ask_user，带问题、字段名、规格路径和续跑命令。此时询问具体软件名或位置，正式版本确认仍在 await_confirmation。

规格确认时，`next_action` 还提示宿主分别核对仿真与综合的验收工具。Icarus 是普通功能仿真的默认项；其他工具根据工程目标、执行主机与已探测的版本填写，缺项再向用户确认。该提示用于规格讨论，实际工具调用沿用各自的执行入口。

新设计的 task_contract 标明 design；从 debug 或 optimize 显式切回新设计时重新建立目标与设计选项。attach_plan 在标准或精简结果中保留顶层 task_type。

task_contract 从显式 --goal、此前的 task.json 或已有规格中的顶层模块描述依序取具体目标。范围和协议可续用；另一个明确目标以独立的范围和协议开始。FPGA/ASIC/纯仿真仍来自 spec 并随规格摘要确认。

host_handoff 从当前原生 get_goal 的 JSON 提取 objective、Codex status 或 DSH phase，以及可用的会话 ID 或目标 id/revision。按是否同一目标、宿主状态及是否已到工程终点，返回主代理应执行的操作。缺少回读时要求读取；未观察到宿主状态时不报告同步成功。

attach_plan 列出各阶段的主责技能和验收条件，按交付范围选择结束于验证或出版。异常或返工沿用调度器的 next_skill 与 active_skills；匹配终点且 passed 才触发完成交接。宿主原生工具调用由当前会话的主代理执行，Python 不访问宿主凭据。

spec 阶段的完成条件包括用户确认实现平台、代码注释语言和行为接口。

新任务的默认计划以正式规格书和最终代码设计手册（各 MD、DOC、PDF）以及 reports/delivery.json 为完成条件。仅显式缩减范围时以验证结束。

`await_confirmation` 的 `ask_user` 同时给出面向宿主的展示指令与面向用户的确认问题。宿主从当前规格整理适用项、约定值及验收例，待选方案先写回草稿；用户同意展示版后才使用 argv_after_approval。

next_action 返回当前动作、产物或待填的命令参数。若当前分派包含 compact，则从 active_skills 取主责和 compact 的真实入口，写入 required_entries。`next_action` 对 `_stage_action` 构造的阶段交接调用 `workspace_handoff`。确定会写规格、模型、RTL、TB、波形或手册及整理工作区时把 workspace 加入 required_entries 并去重；其他可执行动作给出 required_if_creating_or_moving_files，宿主在实际创建或移动前加载。新草稿用模块名和路径生成 init-spec 模板；已有草稿原位编辑。恢复源清单时保留已知验证选项，正式确认命令只能在用户明确同意后使用。

prepare_spec 和 edit_spec 都给出指向同一工程绝对路径的 resume_after_work。填完草稿后执行它，由调度器渲染并登记待审 revision；尚缺目标时命令携带待填的 goal。inspect_format 若含区域发现，动作要求按文件和行号核对依赖后做局部修正。

plan.stages[].order 从 1 开始；默认 1–8，显式 design-only 到第 7 步。current_order 表示当前阶段，即使主责临时交给 debug 或 edit 也保留阶段语义。

非 DSH 的 await_confirmation 返回当前规格文件及审阅命令。运行确认命令会请求本机用户主动确认该版，宿主代理不能代为回答；关闭、无图形环境或拒绝仍停在审阅。

document_blocks 向 edit 交付缺少职责说明的文件、行号和规则，提示按组补 assign 注释或按块补说明，并复用 workspace_handoff 保护写入位置。

write_rtl 与 repair_comb_path 将适用的 pipeline 入口和主责合并在 required_entries。写入动作要求先分析寄存边界和循环结构；修订动作在 brief 中返回同一组 paths 并沿用 workspace 写入要求。

第六阶段完成条件包含跨 wire/assign 路径、公开端口尾注与接口。document_blocks 指明缺少说明或对齐的源码位置。

attach_progress 将设计路线的当前阶段、阶段编号和终态转为 DSH 原生清单。源码定位作为已有 RTL 路线的准备步骤，后续动作由宿主按 plan 的有序步骤执行；仅在设计终态已验收时把设计阶段全部标为完成。

`write_rtl` 回执要求随代码填写并核对模块头、区域与职责说明。修订阶段按 `document_blocks.missing_comments` 定位实体，补充事实后用原清单续跑。

静态审查自动对齐已有注释，缺内容时回到 edit。多目标时序块的建议随当前动作交给模型，模型可直接拆分并用原激励验证，也可保留同块更新。

await_confirmation 直接交付调度器已生成的 question。Codex 原样展示表格、规格链接、波形和修订差异；DSH 继续用该正文打开当前版本确认卡。

write_testbench 的 resume_argv_template 使用具体路径、顶层和两个标记。已有输入清单和标记按原值传回；document_testbench 和 repair_self_check 沿用 verify 主责。

## 可选精度分析

`_stage_action` 为 await_precision_choice 返回互斥的 argv_yes 和 argv_no。prepare_precision 交接精度输入位置、golden 摘要、技能入口及唯一续跑命令。review_precision 提供报告、保留基准和退回规格两条命令。`next_action` 将精度提问直接交宿主，避免误用正式规格确认卡。`attach_plan` 将三种状态的进度归入模型阶段，保持既有 RTL、验证、出版的顺序。

prepare_precision 在原授权动作中提示按任务选择 signals 或 candidates。两者共用当前令牌、golden 摘要和输入文件位置。review_precision 要求同时展示失败样本和误差范围。若候选均未通过，必须说明原因，不把空结果当作成功缩位。

`_stage_action` 将 write_manuals 的 design_manual、spec_files、golden 及 verification_report 提升到 next_action。存在已绑定精度报告时同时给出 precision_report。指导作者先按读者使用顺序独立完成设计手册，再单独核对 manuals.files 清单。

## 结果交接

`_stage_action` 将外部工具已有的候选路径放到 existing_reports，供宿主先确认是否已有可用的结果。write_manuals 在 design_manual.evidence 内交接测试台、仿真摘要和报告清单，要求按阶段写入实际数据并注明来源。缺项或矛盾先核实，不能通过重新运行工具覆盖历史记录。

write_manuals 检查 design_manual.evidence.reports 中的 coverage_review。非空时把手册和验证技能同时加入 required_entries，workspace_handoff 继续补充工作区技能。作者按报告中的指标和原因核对来源、统计范围、计算规则与设计行为。没有数值提示时仍按技能规范核对语义。不会触发重跑或用覆盖目标改写功能仿真判定。

inspect_format 通过 next_action 同时交接 files 和 format_sources。对每个目标用重复的 --source 参数传入原清单，保证独立预览与调度判断一致。未提供清单的诊断分支保留原有动作。

STYLE_QUESTION 将默认紧凑版列在第一项。next_action 将风格选择与规格内容区分，向 RTL 编写、TB 编写和排版阶段提供 code_style 和 format --style 用法。问题答复仍进入原有的起草与确认流程。
