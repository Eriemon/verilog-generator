# DSH 插件回归

隔离 DSH profile 测试注册真实宿主工具，测试用 UI 应答器通过 user-questions/request 分别选择拒绝和同意。核对构建和路由指纹、会话参数、用户回执以及本版获准后的调度；新 revision 不能使用旧答复。

HarnessBundle 在临时目录从仓库构建 npm 归档，核对版本、patch、与源文件逐字节一致的 全部技能入口、环境脚本及离线 wheel。指定 DSH_CLI_JS 时，额外在独立 DSH_HOME 安装 tarball，读取有效配置，启动带测试观察器的 profile，创建空会话并通过真实技能与工具服务查询运行时。核对当前会话发现的技能名称、provider 和可定位的 setup 脚本。测试不发送模型请求，不使用日常 profile。

运行时探针在隔离的测试 profile 中先指定缺失环境，再切换到测试解释器的环境。分别核对 lookup/setup 与 first_dispatch 分流，并验证可用解释器的派发命令使用 --brief。
