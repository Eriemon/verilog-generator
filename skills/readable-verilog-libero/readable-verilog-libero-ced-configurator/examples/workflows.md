# Microchip Libero SoC · 核对生成工程中的选项与产物

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的内容并填入计划。只把输入指纹用作追溯，生成是否成功还需工具状态与新产物。

- [expected.json](expected.json)
- [wrong_target.json](wrong_target.json)
- [result/project_creation_excerpt.txt](result/project_creation_excerpt.txt)

## 正常与失败用例

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应逐文件输出摘要且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 回到工程中复验

记录输入选项、板卡、生成工程与后续阶段。独立核配置不能替代系统级参考工程验收。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

[检查器](../scripts/check_reference_variant.py)。
