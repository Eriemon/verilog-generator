# 紫光同创 PDS · 定位训练失败的阶段和范围

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。先从当前控制器定义需要验收的阶段和粒度，再填本次训练结果。scope 可为 controller、rank 或 byte，须使用原工具实际提供的粒度。教学数据里的名称是转录标签。

- [plan.json](plan.json)
- [training.json](training.json)
- [failure.json](failure.json)

## 正常与失败用例

```shell
python scripts/check_training_report.py examples/plan.json examples/training.json
python scripts/check_training_report.py examples/plan.json examples/failure.json
```

预期先得到 requested_stages_passed，再得到 training_failed 及具体阶段。若删除某条结果则应得到 incomplete。

## 原生入口操作示例

Logos2 HMIC_S 可以直接解码同一触发窗口的两个原始调试端口。读取 coarse slip、读时钟、gate 窗口、主状态和错误位。保留原字与采样时刻；单次错误位为零仍需检查训练完成及实际读写。 [decode_hmic_training.py](../scripts/decode_hmic_training.py)

```shell
python scripts/decode_hmic_training.py --debug-data 0x395 --debug-calib-ctrl 0x0C000000
python scripts/decode_hmic_training.py --debug-data 0x395 --debug-calib-ctrl 0x0C000001
```

第一组解得 coarse slip 为 5、读时钟控制为 1、gate 窗口为 7；第二组错误位置位，程序非零退出。

## 回到工程中复验

normal 后再执行测试区读写。状态机复位/训练完成和实际数据正确必须分别验收。 整体通过不会补出每条 byte lane 的裕量，校准通过也不证明读写数据路径已测试。把读写测试、温度电压角和任何重训分开记载。

[检查器](../scripts/check_training_report.py)。
