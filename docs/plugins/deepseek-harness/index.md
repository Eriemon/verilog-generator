# DeepSeek Harness 第三方插件

`reviewMarkdown` 在发出确认卡和接受批准时逐个检查 `asset_hashes`。路径必须位于当前规格修订目录内，且真实路径与声明位置相同。按文件原始字节计算 SHA-256，核对场景、波形和适用的差异文件。缺少摘要或文件在等待期间改变时直接返回错误，不写批准回执。正文另按 `review_hashes` 核对并送入卡片。

`verilog_runtime` 的工具说明引导新设计在 first_dispatch 同批提交范围题及候选标签。未随首条命令选题时，宿主按 select_spec_questions 的返回值继续。验收范围已明确可用单项确认；原生卡片仍允许自填。

`verilog_confirm_spec` 将当前题目的答案标签传入原生 request.questions[].options；开放题和旧会话的纯文本问题支持自填。hasScopeAnswer 核对返回的单个选项或具体自填答案。多选一时仅填“可以”仍待定。部分完成时按原 ID 缓存已答项，只为同批未答项再次请求；换会话或换选项后使用新的 challenge。正式批准走独立的版本绑定分支。

范围问答用 `spec_1` 等 ID 在同一原生请求内逐题展示。全部答复后，`verilog_confirm_spec` 将答复和批次标识一起记在本地回执，返回 `answered`、原答案和实际下一步命令；相同会话与批次重试直接复用完整答复。正式批准继续单独返回 `approved`，未获得相应回执的 CLI 调用继续等待。

正式确认前，宿主在对话中发送各模块的当前 Markdown 链接。插件通过原生 `plan-review` 问答卡展示这些文件的完整正文与原件链接，并将生成的波形和检查点链接换算为工作目录相对地址。文件须位于本版本的修订目录，字节摘要须与调度状态一致；收到肯定答复时再次校验后才写回执。范围和工具位置问答沿用普通提问。

`verilog_runtime` 返回版本、构建输入指纹 bundle_source_sha256 和实际调度源码指纹 routing_sha256。冷启动先用 setup/lookup 取得解释器，再使用 dispatch_args；冷、暖启动均带真实 session ID。`verilog_confirm_spec` 从当前工作目录读取待答 action，核对所属会话并通过 ctx.userQuestions.ask 等待 UI 答复。只有明确选择“确认当前版本”才登记正式批准；退回、跳过、取消或变更版本均不能批准。回执按提问标识原子写入，包含工具调用 ID；CLI 二次核对。回执与工程状态文件使用同一文件系统信任边界。

本包适配 DSH 0.2.2-rc.5。使用 profile 中的 skill 和 tools 服务。插件注册 套件清单中的 readable-verilog 技能，以及只读工具 `verilog_runtime`。在包含插件归档的目录执行：

```sh
dsh plugin --profile web add ./dsh-readable-verilog-3.8.0.tgz
```

使用 npx 启动 Harness 时，对应命令为 `npx @deepseek-ai/dsh@0.2.2-rc.5 plugin --profile web add ./dsh-readable-verilog-3.8.0.tgz`。TUI 用户将 profile 改为 tui。重新启动该 profile 后，调用 `/readable-verilog-generator`。发行包自带技能文件及 Windows CPython 3.11 离线 wheel；DSH 的 profile 及 peer 依赖由 Harness/pnpm 管理，首次准备 profile 可能需要网络。

`verilog_runtime` 按当前 agent 和 workspace 查找实际生效的技能。工具对 python_candidate 调用 stat；普通文件为 present，返回带 --brief 和 --task-type 占位符的 first_dispatch。宿主先按用户目标填入 design、debug 或 optimize，已有工程追加源清单。missing、not_file 或 inaccessible 时 first_dispatch 为 null。以 workspace 为工作目录，执行 runtime_lookup 检查依赖并取得实际解释器（也可发现旧缓存环境）；缺环境时用 setup 配置，权限问题按所报路径处理。present 只表示文件存在。所有命令沿用会话正常审批。

插件提供 bundled 级技能。若用户目录或项目已有同名技能，DSH 按自身优先级选择；查看 provider 和 skill_directory 即可确认哪份生效。若实际生效的是旧版，请通过其原有安装方式更新，或在没有同名覆盖的独立 profile/home 验证插件。多个 profile 仍可能共享同一个用户技能目录。

首次配置从生效总技能的目录运行 `python -B scripts/setup_environment.py`，随后项目复用同一环境。插件目录受包管理器管理或不可写时，设置 READABLE_VERILOG_ENV 指向专用、可写的持久环境，再运行 setup 或 --check。更新插件后按新安装位置重新检查绑定。Windows x64 CPython 3.11 会优先使用插件自带的 wheel；Icarus、WaveDrom 和文档后端沿用套件原有依赖约定。

卸载该 profile 中的插件使用 `dsh plugin --profile web remove dsh-readable-verilog`。维护者在源码根执行 `python tools/package_dsh_plugin.py` 可重新生成 dist 下的 .tgz。

实现位置为 plugins/deepseek-harness/index.js。apply 复用官方文件系统 provider，以 npm 包中的 skills/ 为 bundled 根，关闭该只读根的文件监听。原生工具按当前 scope 查询生效技能的信息，不启动进程、不初始化环境、不读取用户项目源码。

DSH 的 profile、bundle patch 和 tarball 安装约定见[官方插件发布文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/basic/publish.md)。

规格确认卡在正文上方显示本版 question。若已有获准示例发生变化，question 包含原版与草稿的 model-cases.diff 路径；会话回执仍绑定当前 revision。

web 任务面板由宿主调用原生 todo_write 展示。调度器在绑定会话的 next_action.stage_update 中返回可用参数。阶段变化或新一轮面板清空时同轮同步；已有 RTL 交接后根据已完成的 steps 更新。
