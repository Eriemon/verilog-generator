# 完整设计调度回归

完整工作流的错误轨迹用例核对 TB 修复交接与首个坏值位置。DSH 规格问答回归使用独立临时工作区，检查缺失回执、错误会话、拒绝答复不能清除问题，正确的同批答复才允许进入草稿阶段。

首轮 I²S 用例检查主责选出的时隙位宽、欠载策略两题均进入实际 ask_user 文本。再次调度保留原题，创建草稿后仍等待回答，未回答时拒绝 --confirm；答复后恢复草稿编辑。

`test_simulation_only_skips_synthesis_questions` 以功能仿真任务进入草稿，检查首轮没有预设问卷，续跑只保留已选的 simulation 和 iverilog。`test_revision_model_retry_and_rtl_trace` 从无平台字段的可移植 RTL 规格进入正式确认，并在确认后运行模型与验证。对未确认的同一版本连续调用实际 CLI（完整、brief 输出），两次均须停在 await_confirmation。

`test_first_action_replays_into_path_specific_draft_feedback` 验证最小 init-spec 命令无需平台或软件，且草稿未写入未经选择的工具。`test_external_tools_require_their_own_locations` 验证 Icarus + DC 只问 DC 路径，改用 XSim 只补仿真路径，选择其他须填实际名称，填写后恢复正常编辑。

`test_revision_model_retry_and_rtl_trace` 核对正式确认动作包含本设计的约定表展示指令、面向用户的明确确认问题，以及绑定同一 revision 的批准命令。现有续跑场景覆盖拒绝旧版本与规格变更后再次确认。

确认请求须携带逐模块接口清单。用组合模块核对端口顺序、方向和实际展开位数。

对规格确认和手册阶段分别核对主责、协作技能及 workspace 的阶段任务。

已有根布局的回归在逐拍通过后检查 design_verified=true、下一技能为 manual、整体仍未完成。源码说明与实际导出发生在功能验收之后。

RTL 对拍失败时核对下一任务为 debug，并断言报告锁定 TB 中实际 DUT 实例的失配输出。

模板回归验证多模块展开、未填字段不能进入模型以及原文件不被覆盖。调度回归还分别删除域、触发方式、有效电平和使用条件，确认每种缺项都留在讨论阶段；修改模型和篡改缓存分别验证重新冻结与重建。

`test_revision_model_retry_and_rtl_trace` 在临时工程建立独立的组合设计。顺序核对规格讨论稿与 WaveJSON、旧确认拒绝、模型主动退回、失败锚点不能冻结 golden、修复后的逐拍输出、排版交接、自检顶层缺失及补全后的真实 Icarus 对拍。修改 DUT 后核对首个失配拍；退回规格后保留历史 golden 并阻止当前验收。

对同一组源码先走 design-only，再走完整出版；在重试时使任何新仿真都触发测试失败。验证 CLI 摘要省略逐拍日志且报告文件仍有原始数据，随后增加 include 目录，确认重新运行仿真。

实现目标回归覆盖空目标、无效目标、多模块继承、三个目标的调度以及 FPGA 与总线技能同时进入活动列表。

TB 引用不存在的模块时，实际 Icarus 编译失败。回归核对只有一个执行阶段，调度结果指向 diagnose_structure，定位结果标为 elaboration。

回归从空工程显式登记交付目标与协议，再省略参数续跑；覆盖 Codex 和 DSH 原生目标回读、冲突及暂停的分派。真实 RTL 对拍通过后只对同一活动目标返回宿主完成动作；扩展到手册交付时，待出版状态继续保持活动。

使用不同默认标准输入编码运行子进程，核对 UTF-8 JSON 的中文原生 Goal 与命令行目标能准确匹配。

核对已给目标时首轮展示范围问题、注释语言随规格记录、旧规格默认中文和多模块工程级继承；续跑读取同一选择。

普通新设计不传交付范围参数：测试先确认 spec，再实际运行 RTL/TB；代码手册缺失时须进入 write_manuals，宿主 Goal 继续，不能产生交付完成回执。

回归用真实生成草稿重放 next_action，并检查字段路径、责任归属及重复计划的压缩。用读取外部 offset.txt 的 capture 模型复现被缓存的旧期望；检查已声明/未声明输入的失配、历史保留、文件缺失与缓存命中。

`test_writing_actions_require_compact_before_work` 检查写 RTL、修 RTL 和撰写测试台的必读入口，并验证 brief 输出保留主责、compact 与 workspace 三个入口。排版预览只有创建或移动文件时才要求装载 workspace。端到端调度用例在模型冻结后通过真实的 `dispatch --brief` CLI 再次取得 `write_rtl`，核对生成、压缩和 workspace 三条必读路径。

协作回归在空草稿和含 FPGA/SPI 的 RTL 生成阶段检查状态机、always、单语句紧凑写法、总线和器件专项的入场条件、技能入口相对路径和回交主责。

草稿回归核对无回复时重复调度仍等待、未生成规格，以及 after_user_reply 中的 prepare_spec 和 edit_spec 的续跑命令定位同一工程。简报沿用 --brief，init-spec 命令保持自身参数；原有报告继续提供完整阶段计划。
