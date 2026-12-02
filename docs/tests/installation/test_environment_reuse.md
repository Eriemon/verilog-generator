# 环境复用回归

离线包缺依赖的回归只提供仓库自带的 pyslang wheel，核对构建会准确指出缺少锁定的 nanobind-backend，且不发布残缺套件。

`test_check_missing_environment_creates_nothing` 在空临时目录请求只读检查，并验证父目录也没有创建。`test_ready_environment_returns_without_installing` 在真实套件虚拟环境中观察子进程调用，确认重复初始化只运行隔离解释器探针，即使指定不存在的 wheel 目录也不启动 pip 或 conda。

在临时平台安装到自定义主技能目录后，移除一个必需的脚本并提供空 PATH 和缺失环境。通过真实 CLI 核对五组检查全部返回，缺失文件路径可定位；没有创建环境或修复文件。
