# check_reference_variant.py

Efinix Efinity · Efinity IP 配套可配置板级示例生成。inspect 在项目根中解析指定的原生 XML，先比对根标签，再按计划的元素路径（可含命名空间）、属性或文本取得值。每项须唯一且与所选目标匹配；结果只覆盖所列原生字段，不代表工程已构建。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
