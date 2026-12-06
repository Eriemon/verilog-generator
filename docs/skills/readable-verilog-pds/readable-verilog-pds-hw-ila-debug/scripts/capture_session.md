# capture_session.tcl

source 仅定义四个操作。capture_identity 查询当前核、总线及通道；capture_arm 按当前触发条件等待，capture_immediate 用于即时采样对照，capture_stop 结束等待。各操作要求已连接的 Fabric Debugger 原生会话，不负责配置或下载位流。
