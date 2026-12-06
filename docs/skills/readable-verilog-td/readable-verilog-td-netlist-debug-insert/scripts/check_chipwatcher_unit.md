# check_chipwatcher_unit

先按 XML 原样读取。遇到已知 CWC 写法在 condition 文本中直接保存逻辑与运算符时，仅在内存中转义该节点文本里的裸 `&&`，再解析元数据；不会修改原件或忽略其他格式错误。

read_unit 读取带 instance、clock 和 config 节点的 ChipWatcher XML，要求实例名唯一且处于启用状态，取出器件、时钟极性、深度及 BIT/BID 引用。命令逐项比较用户提供的采样条件；未识别的文件布局或缺失字段返回失败。BIT/BID 只是保存的引用，文件存在、实际网络位序、资源余量和板上采样仍各需证据。
