# 浏览器交互回归

在仓库根目录执行 node --test tests/schematic/test_workspace.cjs。使用已有 Playwright 环境，可通过 NODE_PATH 指向其模块目录，PLAYWRIGHT_BROWSER_PATH 指向本机 Chromium。before 和 after 管理无头浏览器，visit 为每项测试新建独立页面、捕获脚本异常和联网请求，结束后关闭。action 只选当前可见控件，attr 读取绘制结果，drag 发送真鼠标事件。水平路径使用几何中点换算后的屏幕坐标点击。

覆盖模块与网络数量、存储层次、搜索、拖动及连线跟随、撤销重做、布局持久化、折线调整、导航工具、分阶段回放、地址重叠、附加 IP、文件导出和窄屏布局。下载的 SVG 用 DOMParser 检查，JSON 核实设计标识。所有断言只验证界面及演示模型，未调用综合或仿真工具。
