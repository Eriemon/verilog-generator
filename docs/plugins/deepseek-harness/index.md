# DeepSeek Harness 第三方插件

`verilog_runtime` 返回版本、构建输入指纹 bundle_source_sha256 和实际调度源码指纹 routing_sha256。冷启动先用 setup/lookup 取得解释器，再使用 dispatch_args；冷、暖启动均带真实 session ID。`verilog_confirm_spec` 从当前工作目录读取待答 action，核对所属会话并通过 ctx.userQuestions.ask 等待 UI 答复。只有明确选择“确认当前版本”才登记正式批准；退回、跳过、取消或变更版本均不能批准。回执按提问标识原子写入，包含工具调用 ID；CLI 二次核对。回执与工程状态文件使用同一文件系统信任边界。

本包适配 DSH 0.2.2-rc.5。使用 profile 中的 skill 和 tools 服务。插件注册 套件清单中的 readable-verilog 技能，以及只读工具 `verilog_runtime`。在包含插件归档的目录执行：

```sh
dsh plugin --profile web add ./dsh-readable-verilog-3.2.0.tgz
```

使用 npx 启动 Harness 时，对应命令为 `npx @deepseek-ai/dsh@0.2.2-rc.5 plugin --profile web add ./dsh-readable-verilog-3.2.0.tgz`。TUI 用户将 profile 改为 tui。重新启动该 profile 后，调用 `/readable-verilog-generator`。发行包自带技能文件及 Windows CPython 3.11 离线 wheel；DSH 的 profile 及 peer 依赖由 Harness/pnpm 管理，首次准备 profile 可能需要网络。

`verilog_runtime` 按当前 agent 和 workspace 查找实际生效的技能。工具对 python_candidate 调用 stat；普通文件为 present，返回带 --brief 和 --task-type 占位符的 first_dispatch。宿主先按用户目标填入 design、debug 或 optimize，已有工程追加源清单。missing、not_file 或 inaccessible 时 first_dispatch 为 null。以 workspace 为工作目录，执行 runtime_lookup 检查依赖并取得实际解释器（也可发现旧缓存环境）；缺环境时用 setup 配置，权限问题按所报路径处理。present 只表示文件存在。所有命令沿用会话正常审批。

插件提供 bundled 级技能。若用户目录或项目已有同名技能，DSH 按自身优先级选择；查看 provider 和 skill_directory 即可确认哪份生效。若实际生效的是旧版，请通过其原有安装方式更新，或在没有同名覆盖的独立 profile/home 验证插件。多个 profile 仍可能共享同一个用户技能目录。

首次配置从生效总技能的目录运行 `python -B scripts/setup_environment.py`，随后项目复用同一环境。插件目录受包管理器管理或不可写时，设置 READABLE_VERILOG_ENV 指向专用、可写的持久环境，再运行 setup 或 --check。更新插件后按新安装位置重新检查绑定。Windows x64 CPython 3.11 会优先使用插件自带的 wheel；Icarus、WaveDrom 和文档后端沿用套件原有依赖约定。

卸载该 profile 中的插件使用 `dsh plugin --profile web remove dsh-readable-verilog`。维护者在源码根执行 `python tools/package_dsh_plugin.py` 可重新生成 dist 下的 .tgz。

实现位置为 plugins/deepseek-harness/index.js。apply 复用官方文件系统 provider，以 npm 包中的 skills/ 为 bundled 根，关闭该只读根的文件监听。原生工具按当前 scope 查询生效技能的信息，不启动进程、不初始化环境、不读取用户项目源码。

DSH 的 profile、bundle patch 和 tarball 安装约定见[官方插件发布文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/basic/publish.md)。
