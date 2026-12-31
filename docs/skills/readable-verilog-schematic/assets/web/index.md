# RTL 设计工作台入口

由 schematic 命令提供 HTML、CSS、离线布局引擎、diagram.js 和 app.js。保留原样例的控件结构和 Lucide 图标许可。真实页面以原理图、RTL 源码和层次导航取代模拟进度、固定地址及虚构拓扑。工具栏可切换指针、缩放、撤销、当前模块参数、自动布局、刷新和查找。界面需要本地数据接口，不通过文件 URL 直接打开。

顶部 sync 展示自动检查与连接状态，problem 提供错误诊断入口。侧栏 activity 可折叠，checked、rtlStats 与 progressBody 分别显示源码检查时间、当前工程统计和调度阶段。没有调度记录时仍可监视 RTL。

## 工程工作台的分区

index.html 在顶部使用内置 SVG 芯片标记和只读状态。segments 将原理图与源码两个页签放在同一个 tablist，文件名与面板按钮位于其外。hierarchy 只包裹层次标题与实例树，保持 tree、inspect 与 activity 的独立滚动区域。恢复默认值和恢复走线共用 RotateCcw 图标。所有控件沿用原来的数据动作和 ID，不引入外部字体、脚本或图标请求。

revisionPanel 是任务进度和层次树之间可折叠的修订列表，revisionCount 显示待审阅数或记录总数。旧服务没有 rtlEdit 能力时不显示此入口。

工具栏提供复位配置，按服务能力显示。editor.js 在 app.js 启动前声明整页编辑、工程复位与审阅交互处理函数，原端口和模块配置入口不变。
