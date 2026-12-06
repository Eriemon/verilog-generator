# 规格字段与需求检查

`validate` 按模块遍历公开接口，检查模块和端口名称唯一、方向、正整数位宽及单比特时钟的频率。它用声明构造端点索引，对显式给出的模块间连接核对端点、方向和位宽，并收集尚未关闭的需求。输入采用 UTF-8 JSON。

`fields_checked` 仅表示脚本检查的字段有效；功能时序仍需按用户的拍序示例核验。无效结构、读文件失败、待定项均以非零状态退出。

参数、使用示例与交付条件见[对应技能](../../../../../skills/readable-verilog-pds/readable-verilog-pds-spec-generator/SKILL.md)。
