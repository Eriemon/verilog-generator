# 独立原理图工作区

直接打开 tools/schematic/index.html，或打开已内嵌样式和脚本的 output/schematic/Verilog-Generator.html。无需联网或安装运行环境。按顺序加载 diagram.js 的演示拓扑和 SVG 绘图函数，再由 app.js 绑定控件。图标以本地 SVG symbol 提供，Lucide 和 Feather 许可随页面保留。

原理图页以设计画布为主体，工具栏负责选择、平移、缩放、整理、添加 IP 和检查。地址编辑器使用相同的地址分配表。右栏回放任务进度并在层次列表、模块属性和网络属性之间切换。键盘和指针都可操作常用控件。页面只展示内置的设计片段，空闲的中断端口未纳入示例连线。

单文件副本将 HTML 中的 workspace.css 引用替换为内联 style，两个脚本按原顺序内联。更新源文件后须重新生成副本，并对照入口页检查初始画面和操作。
