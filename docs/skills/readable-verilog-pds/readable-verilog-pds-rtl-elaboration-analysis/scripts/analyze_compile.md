# 编译日志判定

`analyze` 顺序扫描一份单次运行日志，保存错误、警告的原文与行号，记录原生 Compile 完成标记。输入支持 UTF-8 和带字节序标记的 UTF-16 重定向日志。

只要出现错误就返回 `failed` 和首条错误。无错误且出现完成动作才返回 `compiled`。只有警告或日志截断且缺少完成证据返回 `incomplete`。源文件和父实例需根据日志另行核对。

参数、使用示例与交付条件见[对应技能](../../../../../skills/readable-verilog-pds/readable-verilog-pds-rtl-elaboration-analysis/SKILL.md)。
