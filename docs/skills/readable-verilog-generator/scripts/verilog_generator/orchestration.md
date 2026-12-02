# 交付目标、阶段编排和宿主回读

task_contract 从显式 --goal、此前的 task.json 或已有规格中的顶层模块描述依序取具体目标。范围和协议可续用；另一个明确目标以独立的范围和协议开始。FPGA/ASIC/纯仿真仍来自 spec 并随规格摘要确认。

host_handoff 从当前原生 get_goal 的 JSON 提取 objective、Codex status 或 DSH phase，以及可用的会话 ID 或目标 id/revision。按是否同一目标、宿主状态及是否已到工程终点，返回主代理应执行的操作。缺少回读时要求读取；未观察到宿主状态时不报告同步成功。

attach_plan 列出各阶段的主责技能和验收条件，按交付范围选择结束于验证或出版。异常或返工沿用调度器的 next_skill 与 active_skills；匹配终点且 passed 才触发完成交接。宿主原生工具调用由当前会话的主代理执行，Python 不访问宿主凭据。

spec 阶段的完成条件包括用户确认实现平台、代码注释语言和行为接口。

新任务的默认计划以正式规格书和最终代码设计手册（各 MD、DOC、PDF）以及 reports/delivery.json 为完成条件。仅显式缩减范围时以验证结束。

next_action 返回当前动作、产物或待填的命令参数。新草稿根据模块、平台、语言生成 init-spec 模板；已有草稿原位编辑。恢复源清单时保留已知验证选项，正式确认命令只能在用户明确同意后使用。

plan.stages[].order 从 1 开始；默认 1–8，显式 design-only 到第 7 步。current_order 表示当前阶段，即使主责临时交给 debug 或 edit 也保留阶段语义。
