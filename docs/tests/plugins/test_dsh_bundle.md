# DSH 插件回归

包布局测试按技能独立名称检查 npm 路径，再依源码布局读取该专题的 SKILL.md 并逐字节比较。

scope-probe 用测试应答器检查原生选项数组。第一题直接点选，第二题仅填“可以”时保持待答；下一次请求只含第二题，可用自填方案完成。再读完整回执不重复弹窗，正式规格的批准回归独立验证。

同一隔离 profile 另起 scope-probe 会话，用原生问答服务分别回答两项规格问题。重试该批次时应答器仅被调用一次。返回的 after-reply 命令包含 --brief 和 --spec-answered，实际 CLI 使用对应回执继续起草。

隔离 profile 使用包含两个模块的规格。测试应答器接收真实 userQuestions 服务派发的请求，核对 plan-review 类型、两份原件链接，以及去除工作目录链接前缀后与各模块原 Markdown 一致的全文。

隔离 DSH profile 测试注册真实宿主工具，测试用 UI 应答器通过 user-questions/request 分别选择拒绝和同意。核对构建和路由指纹、会话参数、用户回执以及本版获准后的调度；新 revision 不能使用旧答复。

HarnessBundle 在临时目录从仓库构建 npm 归档，核对版本、patch、与源文件逐字节一致的 全部技能入口、环境脚本及离线 wheel。指定 DSH_CLI_JS 时，额外在独立 DSH_HOME 安装 tarball，读取有效配置，启动带测试观察器的 profile，创建空会话并通过真实技能与工具服务查询运行时。核对当前会话发现的技能名称、provider 和可定位的 setup 脚本。测试不发送模型请求，不使用日常 profile。

运行时探针在隔离的测试 profile 中先指定缺失环境，再切换到测试解释器的环境。分别核对 lookup/setup 与 first_dispatch 分流，并验证可用解释器的派发命令使用 --brief。

## 正式送审简报

隔离 DSH 测试在多模块规格送审时检查原生确认工具、等待标志，以及行动项内的完整文件清单。随后实际展示两份 Markdown，分别验证退回和同意的回执。

正式确认的双模块用例核对 brief 中有两张送审表，确认卡的 detail 包含同一份完整 question。

`test_pack_uses_plugin_readme_with_versioned_links` 读取实际 TGZ 的插件清单和 README，移除本版文档和媒体 URL 前缀后与插件首页源稿逐字比较。核对简介包含精度分析、安装命令使用包名、亮点标题匹配版本、视频指向 GitHub 演示区，且演示 GIF、总技能入口与代码块完整。

交互测试在首批具体问题后回答新增的排版风格项，检查补问只展示未答题，重放仍保留原题号及顺序。
