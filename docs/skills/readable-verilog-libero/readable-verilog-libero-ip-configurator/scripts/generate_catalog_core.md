# generate_catalog_core.tcl

在打开的目标工程中加载。generate_catalog_core 接收当前 Catalog 的完整 VLNV、新组件名和原生 NAME:VALUE 参数列表；空列表使用核心默认配置。函数先检查参数格式，再调用原生创建和生成命令。不同核心的合法字段由 Libero 校验。已有同名组件应走原工程的修改流程；脚本只用于新组件。命令返回后须检查组件声明、生成结果以及 SmartDesign 上层连接。
