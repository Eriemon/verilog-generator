# 紫光同创 PDS · 核对生成工程中的选项与产物

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的原生 XML 字段并填入计划。逐项核对根节点以及预期字段是否唯一；生成是否成功还需工具状态与新产物。

- [expected.json](expected.json)
- [wrong_target.json](wrong_target.json)
- [result/reference.idf](result/reference.idf)

## 正常与失败用例

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应输出每项字段的实际值且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 回到工程中复验

下列命令用只有 IDF 节选的夹具模拟工程漏交。它应非零退出并指出缺少实现工程。真实生成目录中传入实际 PDS、FDC 相对路径后，输出给出两个文件的大小和 XML 字段读回。

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result --project pnr/memory_demo.pds --constraints pnr/memory_demo.fdc
```

交付请求的示例变体和其生成证据；生成、仿真、实现和上板校准分别记录。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

[检查器](../scripts/check_reference_variant.py)。
