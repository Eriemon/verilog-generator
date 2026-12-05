# 手册核对与发布

发布版本摘要包含所选转换后端。转换超时时返回同会话诊断命令与无界面后端选择方式；只有通过格式检查的完整暂存结果才会发布。

publish 对指定后端调用一次；默认 Word。转换超时或失败保留后端诊断，成功后校验 DOC/PDF 文件签名。

`publish_final_spec` 从已验证归档同步 spec/spec.md、spec/spec.doc 和 spec/spec.pdf。规格引用的本地附件随对应的 media/ 发布，三份文件在替换失败时回滚。独立修改过的目标文件会报告冲突，归档与人工文件均保留。返回的 final_spec 列出三个稳定入口，完整调度随 delivery.json 一并记录。

symbols 从 Python AST 提取完整的类/方法/函数路径，从 Verilog 语法节点提取模块、接口、参数和函数/task。`audit` 为每个源码路径映射 docs/<原相对路径>.md，核对当前源码 SHA-256、四个具备正文的章节及可提取的源码对象。内容的功能正确性和能否复现由手册技能根据规格、源码及验证记录复核。

`compile_markdown` 从原 Markdown 的位置解析资源，将本地图片和 WaveJSON 按内容摘要复制到交付目录，改写引用，保留常规围栏代码。`publish` 汇集规格册、实现册和每份逐文件说明，在临时目录完成 DOC/PDF 转换与签名检查。以输入摘要发布版本目录；重复导出验证回执和产物内容，失败时不替换历史版本。

出版缓存按输入文件、导出脚本与选择的后端计算摘要。

Linux 出版调用 Bash 的 export_documents.sh，Auto 默认选 Writer。缓存摘要含 Shell 入口和 writer_layout.py；Windows 保持 Word 导出路径。成品均沿用现有 DOC 和 PDF 签名校验。
