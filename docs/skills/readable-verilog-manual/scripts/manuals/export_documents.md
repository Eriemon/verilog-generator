# 转换 Markdown 为 Word DOC 与 PDF

在 Windows 上，Word 和 Auto 导出由同一 PowerShell 安装下的子进程执行，继承当前权限。父进程为本次调用分配 GUID。子进程通过工作目录检查、启动 Word 并设置可见性及提示策略后，才创建对应的 `.render-<GUID>` 目录；Auto 选定 Writer 时也在同一位置标记就绪。父进程最多等待启动 45 秒，就绪后允许大文档继续转换。启动超时只结束本次 PowerShell 子进程，报错提醒检查 Word 的工作文件对话框和缓存权限。Auto 可转用已发现的 Writer。强制 Word 模式返回失败。

安装器通过 `-CheckDependencies` 读取英文诊断。转换器不可用时列出检查过的 PowerShell 组件；缺少导出后端时指出所选后端及可用的安装方式。

Windows 后端在 COM 激活前创建、写入并自动删除专用探针，覆盖 TEMP、TMP、系统临时目录、用户 InternetCache 和 Content.Word。仅在实际导出且缓存父目录可写时尝试创建缺失的 Content.Word。`-CheckWordFolders` 单独执行检查，不启动 Office，不补建目录。路径无效或不可写时报告路径和系统异常。

`-Backend` 或环境变量 READABLE_VERILOG_DOC_BACKEND 选择 Auto、Word、LibreOffice。Auto 遇到预检、Word 激活或文档转换异常时，使用已发现的 LibreOffice；强制指定 Word 时保留诊断。LibreOffice 的临时目录和用户配置指向本次暂存目录，退出后恢复进程变量。桌面预览也可能产生同文案提示，应在实际报错的账户与进程环境中核对。[微软 Office 工作文件故障说明](https://learn.microsoft.com/en-us/previous-versions/troubleshoot/microsoft-365/microsoft-365-apps/office-suite-problems/no-file-previews-file-explorer-switching-to-32-bit)

交付的 media/ 属于附件目录，即使包含 Markdown 原始资料也不作为手册重新转换。

Word 表格统一通过整张表的 `Range.Cells.Shading` 设置纹理和前景、背景色。每张表只提交一组 COM 属性写入，逐拍波形表的单元格数不会增加这些跨进程调用。

当 Word 已激活但 `Documents.Open` 拒绝打开暂存 HTML 时，Auto 且存在 Writer 的路径沿用 Writer 回退。其余 Word 路径创建空白文档，经 `Document.Content.InsertFile` 导入同一个 HTML，再执行原有的表格、图片排版、DOC 保存及 PDF 导出。两种导入都失败时，异常保留两个调用的错误，并标明输入文件。

文件仍被占用时，脚本把该 HTML 记下来，在关闭本次 Word 实例后再删除。转换失败时，关闭文档、退出 Word 或删除文件产生的次生异常以警告记录，主错误继续返回。转换成功但最终清理失败时命令仍返回失败，避免把临时文件计入发布回执。

HTML 输出将独立图片段落和表格置中，表头及单元格使用透明背景。Word 后端显式设置表格行对齐、单元格段落和图片所在段落为居中，并将底纹纹理清空、填充色恢复为自动；保存 DOC 和导出 PDF 共用这份版式。文档格式脚本与写作规范均随 manual 子技能安装。

脚本一次枚举暂存交付中的 Markdown，以 PowerShell 7 的 ConvertFrom-Markdown 渲染表格、正文和代码围栏，并定位交付目录内的图片。Windows 首选隐藏的独立 Word 实例，关闭宏并使用 A4、表格适应页面、图形等比缩放；显式以 Word 97–2003 二进制格式保存 DOC 并输出 PDF。无 Word 时使用本机 LibreOffice Writer 的 MS Word 97 与 writer_pdf_Export 过滤器，各次导出使用隔离配置目录。所有输入复用转换进程或该配置；无论结果如何均关闭所创建的文档/实例并清理临时 HTML。

规格参数、接口表按 A4 可用正文宽度设置三个物理列宽。Word 可能把从 HTML 导入的规则矩形表标为非 Uniform，故按已知表头及列数识别，切换打印视图并关闭自动调整。首行跟随首条数据一起分页，后续行正常续页。打印版略去 WaveJSON 附件链接。

-CheckDependencies 试转一个标题和表格，报告选中的 Markdown 解析器，再按 -Backend 或 READABLE_VERILOG_DOC_BACKEND 检查 Word COM 注册或 Writer 程序。实际导出沿用相同选择逻辑。cmdlet 不可用时从 $PSHOME 加载 Markdig.Signed.dll，并启用其 Markdown 扩展；两条路径都不可用时在创建临时目录和启动 Office 前返回错误。-CheckWordFolders 仍单独检查目录写权限。

Format-ReadableTable 在 HTML 导入前处理规则 Markdown 表。按文字展示长度估算列宽，对宽说明矩阵改用每行一个标题、每列一条带标签的事实，相邻相同内容合并。简短比较表使用正文宽度和有下限的列权重；Word 和 Writer 共用 HTML，Word 对规则表再按页边距设定列宽。已有合并单元格保留原布局。

规格图与紧邻的读图说明在 HTML 中合并为同一段，Word 图段启用 KeepTogether，避免解释被单独排到下一页。
