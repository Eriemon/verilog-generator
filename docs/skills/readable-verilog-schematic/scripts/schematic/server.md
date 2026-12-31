# 本机原理图服务

serve 在启动后打印当前本机 URL，终端中断关闭服务。create_server 仅监听 127.0.0.1。Handler.permitted 校验主机、来源与跨站标记。reply 设定媒体类型、禁止缓存和嵌套页面。只提供明确列出的前端资源和当前工程快照，log_message 不输出常规请求。工程目录没有文件浏览接口。

GET /api/design 交付当前快照以及对应顶层的布局。POST 使用 X-Schematic 请求头和当前 revision。preview 在内存中展开参数，refresh 仅在新快照完整后替换旧值，layout 只写展示位置。请求加锁处理，旧版本、无效负载、过大的请求和不允许的目标不执行写入。手动刷新与定时刷新共用同一个 Monitor。

layout_path 将布局限定在工程工作流目录并拒绝链接。validate_layout 检查位置、折点和锁定 ID，防止把任意内容当作 SVG 坐标。save_layout 按顶层保留其他布局，以同目录临时文件和原子替换交付新结果。不得将监听地址改为公网地址。

Server.service_actions 在本地 HTTP 循环中推进监视器。GET /api/design 返回最后有效图、对应布局和 live 状态。Handler.stream 为 GET /api/events 写入同源 SSE 状态与心跳，不在通知中复制源代码。新连接立即获得当前版本。断开只结束该连接，server_close 唤醒所有等待者。

## 显式参数写入

GET /api/design 的 parameterWrite 表明服务具备参数保存能力。POST /api/parameters 使用已有的本机同源检查、自定义请求头、请求体上限和 revision 门控。只接受所选层次 path 和参数 values，不接受目标文件或任意编辑脚本。处理器在监视器的互斥区内拒绝失效快照，调用 save_parameters 并立即强制解析。返回保存的相对文件名及最新 live 状态，普通监视订阅者同步刷新。

GET /api/design 通过 rtlEdit 告知网页支持源码编辑。GET /api/revisions 返回本地历史。POST /api/selection、/api/diff、/api/edit 使用与参数写入相同的同源、版本和解析状态检查。仅 edit 写文件并立即通知监视器。

新增 editor.js 静态文件及 workspaceEdit 能力标识。同源 POST 的 reset-options 枚举当前候选，workspace-diff 和 workspace-save 分别预览与写入，reply 记录本轮用户意见。源版本不符时拒绝保存，提交成功后唤醒监视器。
