# 工程任务与宿主 Goal

Python 负责工程状态；主代理在发起请求的原会话中调用宿主原生工具。首轮、恢复会话以及宣布完成前读取 get_goal。以同一句包含完成条件的文字创建宿主目标和 dispatch --goal。遵守宿主对用户授权、活动目标和暂停的规则。

把本轮真实的 get_goal 返回对象传给 `dispatch --host-goal-file <回读.json>`，也可用 `--host-goal-file -` 从标准输入传入。传入包含 goal 字段的 JSON，保留原字段。回执文件放在 reports/workflow 下；续跑时刷新观察值。旧的 last-run.json 只用于查看历史。

| host_goal.action | 主代理接下来执行 |
|---|---|
| define_objective / get_goal | 先从需求提取可验收目标，或读取当前宿主 Goal。 |
| create_goal | 具备用户授权时调用原生 create_goal，使用返回的同一目标继续；宿主没有相应能力时告知用户，并沿本地计划推进。 |
| continue | 执行当前分派。正常阶段切换保持同一个 Goal。 |
| resolve_goal_conflict / await_user_resume | 告知用户当前有另一目标或已暂停/阻塞。等待用户裁决，保留工程任务。 |
| check_completion | 宿主已标完成，但本次工程验收尚未成立。报告差异，按用户决定继续。 |
| update_goal_complete | 先核对本次用户要求已全部满足，并用最新 get_goal 确认仍为同一目标，再调用 update_goal。回读确认后报告真实完成状态。 |
| none | 没有待执行的宿主操作。 |

Codex 使用会话暴露的原生工具，完成调用使用 status=complete。DeepSeek Harness 的 tool-goal 使用 action=complete，并传最新回读的 id（参数 goal_id）和 revision。若 revision 已变，重新读取并核对。规格待确认是工程等待点，按宿主规则处理暂停、恢复与 blocked；自动续跑能力由宿主配置决定。

[Codex Goals](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex) · [DeepSeek Harness tool-goal](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/goal/tool-goal/README.md)
