# 可参数化模块模板

可选 bus_interfaces 初始为空。需要总线时逐接口填 name、protocol、role、transfer，并记录版本、时钟域及启用的可选信号。标准协议与定制协议都保留用户确认的边界。

时序示例条目填写 feature、initial_state、input_condition 和 effect。包含模型场景时用 model_case 绑定实际输入与输出检查点，避免规格文档和模型工作使用两套不一致的数字。

`init-spec` 读取同目录结构下的 module-spec.json，为每个指定模块建立独立记录。单模块的 model_cases 随记录保存；多模块合并后放到文档顶层。模板保留空参数、端口、功能块和波形条目供作者按数量展开。固定设计将 parameters 填为 []，不用占位参数。实际取值和完整示例见规格技能的 references/contract.md。

单模块草稿预留 input_defaults、按变化拍填写的 model_cases，以及通过 model_case 和 signals 引用这些数据的功能图。命令回执给出可替换的成对示例。多个模块共用目标与验收场景，模块端口仍逐个列出。
