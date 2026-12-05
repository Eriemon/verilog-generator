# Markdown 导出为 DOC 和 PDF

默认在 Windows 桌面会话启动 Word。旧参数 Auto 与 Word 等效。只有主动指定 LibreOffice 才查找并使用本机 Writer。脚本复用已有程序，无安装步骤。

- 启动前检查当前账户的 TEMP 与 Word 缓存是否可写；启动等待限时 45 秒。失败保留路径、COM 诊断或超时原因。
- ConvertFrom-Markdown 或 PowerShell 自带 Markdig 生成 HTML。Word 优先打开 HTML；导入失败时在同一 Word 实例中用空白文档的 InsertFile 重试，两次均失败则报告原始错误。
- Word 在原图位调用 InlineShapes.AddPicture，以嵌入方式保存本地波形。显式选择 Writer 时，HTML 使用 data URI 并保留 SVG 宽高比。普通表格保留表结构，设置外框和内部横竖线；密集相位矩阵仍可转换为分项说明。
- 每篇 Markdown 在暂存目录生成一份正式 DOC 和一份 PDF，再移入交付目录。异常时关闭本次打开的文件与 Office 实例，清理临时 HTML。无需生成对照文档或调用 Poppler。

Word 找到 RVGPICTURE 定位标记后，先清空其文字，再折叠范围插入内嵌图片。最终只对图片所在段落居中，保证 PDF 中不会出现影响图位的内部标记。
