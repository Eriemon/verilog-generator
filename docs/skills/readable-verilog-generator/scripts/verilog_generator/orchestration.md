# 交付目标、阶段编排和宿主回读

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
