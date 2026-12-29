# Word 打开 HTML 失败后的导出回归

测试驱动直接调用带本次 `WordWorkerId` 的转换阶段，使注入的 COM 测试替身与导入代码在同一 PowerShell 会话运行。启动超时由独立的进程级用例覆盖。

`WordHtmlImport.export` 在临时目录写入带中文标题和表格的 Markdown，调用生产 PowerShell 脚本。驱动只替换创建 Word 的 COM 边界，使打开 HTML 确定抛出事件错误。

`test_locked_html_does_not_hide_word_failure` 用真实文件句柄锁住 HTML，使后续清理触发 Windows 共享冲突，同时令创建空白文档及退出 Word 失败。它检查调用方仍收到两次导入错误、退出码非零，且没有生成 DOC。

`test_real_word_exports_after_open_fails` 需要 Windows 桌面 Word 和环境变量 `RVG_TEST_DESKTOP_WORD=1`。首次打开仍注入错误，之后的建文档、导入、排版及两种导出均使用真实 Word。用例重新打开二进制 DOC 核对中文标题、表格和数值，并核对 DOC/PDF 文件头及临时文件清理。两个用例都在退出时关闭各自持有的资源。

真实 Word 用例同时读取重开后的第二张接口表。它比较列宽之和与纸张正文宽度，以及说明列在正文中占用的比例，捕获转换后整表或说明列收窄的问题。直接读取首行数据格的段落与单元格属性，核对信号名水平和垂直居中、方向和位宽两列分别居中、第四列说明左对齐且占比至少 55%，避免只检查表头而漏掉正文错位。

缺少 cmdlet 的用例在命令发现处隐藏 ConvertFrom-Markdown，检查送到 Office 导入边界的实际 HTML 是否保留中文标题、表格和单元格值。Word 的错误只用于停止导出，不充当 DOC/PDF 验收。

宽相位矩阵实际经过 Markdown/HTML 导入链：核对每个动作和出口保留、同左正确展开，并检查短值表继续使用带列宽的表格。

检查 HTML 时核对单元格内显式边框，避免只有样式表声明而导入器忽略实际网格。

省略 -Backend 的回归走默认 Word，覆盖 HTML 导入错误、表格边框与失败清理。

真实 Word 回退导入用例包含一张原生 Markdown SVG 图，重开二进制 DOC 后核对内嵌类型和居中段落，并检查定位标记没有留在正文。

`test_spec_math_and_typography_are_scoped` 用同一份含行内公式、独立公式和缩进伪代码的 Markdown 分别模拟正式规格、模块规格、实现手册和普通文件。读取导入前的 HTML，检查字体族、黑色文字、乘号、下标和注释缩进。总册和源码说明必须与规格样式一致，普通 notes.md 保留原字体。该用例在 Word 导入边界截取内容，真实成品由独立的桌面 Word 用例和样例导出检查。

真实桌面回读还检查封面与目录构成独立前置节，正文为第二节。保存后的 DOC 须能读到一个原生目录且目录包含“接口”。沿用原有图片嵌入、跨页表格、正文及 PDF 文件签名检查。

`test_manual_book_and_individual_word_documents` 在临时目录分别导出实现总册与 RTL 说明。回读 DOC，检查总册有独立封面、正文和目录，源码说明只有一个节、没有目录、页眉为源码说明。两者复用相同的接口表和图片验收。
