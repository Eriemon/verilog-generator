# Linux Writer 导入版式

`check_media` 遍历 Pandoc JSON 的 Image 节点。它按当前 Markdown 目录解析 URL 转义和相对路径，核实图片在交付根内且文件存在；外部地址、失效引用及越界链接报错。

`prepare` 读取 Pandoc 的临时 DOCX，检查 drawing 图片使用嵌入关系，将所属段落设为居中，并设置各表的整体对齐、四边和内部横纵线。`child` 获取或补齐同一命名空间的直接属性节点。除正文 XML 外，各关系、图片资源和样式文件原样复制到新的 Writer 输入文件。
