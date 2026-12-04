# 开放平台浅目录资源

flat_path 将受管相对路径映射为可直接审查的脚本、参考资料或模板文件名。prepare 读取 templates/suite-files.json，以其 SHA-256 标识独立缓存。初次准备时逐项验证文件内容并在临时目录按原目录结构写出，通过后重命名；同时准备同版时复用已完成目录。打印总技能所在位置，后续直接复用。程序不下载、不初始化虚拟环境，--cache-dir 可选择其他缓存位置。

rebase_links 在打包与准备时共用：按源入口计算相对资源目标，再从目标入口重算路径；锚点和外部 URL 保留。prepare 对每份 SKILL.md 先还原原目录链接，再比对规范源文件摘要。

CLI 带 --setup 时，在恢复并核对技能树之后，先以 --check 检查实际隔离环境。缺失时从显式 --offline-bundle、工程目录、上传包目录或其父目录选择配套 ZIP；无 ZIP 则直接启动在线安装器。安装输出写 stderr，stdout 保持单一技能路径。阻塞报告采用 --blocked-markdown 或工程默认 output 路径。
