# 京微齐力 Fuxi · 核对 Debug Insert 单元与启用的 DXC

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。从本次 AMV、DXC 和工程启用状态读取字段，按原生显示顺序填写采样与触发位。保留原始工程和文件，此 JSON 是对照清单。

- [plan.json](plan.json)
- [saved.json](saved.json)
- [conflict.json](conflict.json)

## 正常与失败用例

```shell
python scripts/check_debug_binding.py examples/plan.json examples/saved.json
python scripts/check_debug_binding.py examples/plan.json examples/conflict.json
```

第一条各项匹配；第二条同时标明手动 Debugware 和活动 DXC，应非零退出。把数据位调换顺序也会触发差异。

## 回到工程中复验

配套 ADF 用于后续 Real Time Debug；只生成 DXC 时只报告配置已保存，不报告已经插入或抓波。依据为原厂 Fuxi User Guide 入口及京微齐力署名的 Debug Insert 工具说明。 即使字段匹配也只证明保存配置吻合。是否真正插入要看本轮实现日志、资源变化与 ACF；是否抓到触发还需真实会话。

[检查器](../scripts/check_debug_binding.py)。
