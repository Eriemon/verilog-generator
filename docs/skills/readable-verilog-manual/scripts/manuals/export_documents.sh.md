# Linux 文档导出

用 `bash export_documents.sh DIRECTORY` 递归导出 Markdown，同一文件的二进制 Word 97 DOC 和 PDF 写在原文旁边。根目录的 media 文件夹和本次转换暂存区跳过。`--check-dependencies` 检查 Pandoc、Python 3 和 Writer 的可执行文件；Auto 或 LibreOffice 选择 Linux Writer，其他后端报告错误。

脚本从每份原文所在目录解析图片。Pandoc 解析 GFM 后将语法树交给 writer_layout.py 核验本地图像，再生成嵌图 DOCX。图片处理警告会中止发布；若所用 Pandoc 版本需要 SVG 光栅化工具，应按实际诊断检查已有转换程序。Writer 用独立临时配置从同一排版中间件导出两种成品。只有两份输出都已生成才替换对应文件。临时文件在退出时清理，失败返回非零。
