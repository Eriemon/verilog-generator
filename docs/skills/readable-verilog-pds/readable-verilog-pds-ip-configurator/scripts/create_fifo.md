# 新建 FIFO 实例

`create` 是同步 FIFO 演练的预设，向本技能的 generate_from_catalog.generate 传入指定模型、目标和参数，并要求模型名为 Logos DRM Based FIFO。地址宽度 9 表示每侧 512 个字。通用生成函数负责参数发现、输出目录和厂商生成验证。

新目录中写入本次构造的 IDF，再复用本技能的 check_idf 调用原生生成器并对生成后的参数及模块名做读回。已存在的目录、缺失的参数、模型不匹配或原生错误均阻止交付。
