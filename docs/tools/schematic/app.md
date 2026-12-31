# 原理图交互与本地状态

本地状态只含相对初始布局的模块位置、走线折点、附加模块和地址。storage.load 与 save 使用当前浏览器的 localStorage，保存失败时提示导出。edit 在命令前复制数据，remember 对比变更并记录可撤销动作，historyMove 在两个历史栈之间移动状态。一次拖动只记一次动作。自动布局恢复样例的初始位置和默认连线，额外模块放在右侧。保存不修改 RTL。

activeIDs、visibleNodes 和 activeNets 按演示阶段选择对象，coordinates 计算实际端点。routing 从端点与交替的横纵折点生成正交路径。点对点线路选中后可拖动中间线段。共享信号使用固定分线点，端点随模块移动。bounds、fit 和 viewport 计算全图范围、比例与平移，zoom 用鼠标位置固定缩放中心。localPoint 将指针换算到设计坐标，start、motion、finish 处理捕获、移动、吸附、取消和提交。

draw 组合网络、外部接口和模块。choose、inspect 和 results 负责选择、高亮、层次与检索。openMemory 只展示本地存储的内部结构示意。dock 和 adapt 适配视口。render 统一刷新。progress、play、pause、advance 按用户操作控制示例帧，时间只代表演示。switchTab 切换原理图与地址表。addressPage、addressError 和 failures 检查地址边界、对齐、重叠及示例中已声明的网络端点，并提示未连接的附加 IP。未执行 EDA 验收。

run 分发工具栏与键盘动作。popup、modal 与 toast 分别用于菜单、对话框和状态反馈。addIP 放置可移动的演示模块，未实现任意端口布线。download 将当前可见图导出为 SVG 或将布局保存为 JSON，不把交互选框、播放时的占位框写入 SVG。
