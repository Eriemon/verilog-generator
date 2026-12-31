# RTL 整页编辑、复位和审阅

对应 skills/readable-verilog-schematic/assets/web/editor.js。startFileEditor 从当前源文件建立草稿，保留查看位置。atCursor 将制表位和常用全角字符折算为显示列。update 同步高亮、行号及脏状态。Tab 在光标处输入制表符，Enter 继承缩进。send 分别调用候选预览或保存，错误时保留输入并按行列定位。leave 返回查看页并消费待处理更新。

resetChoices 提供四种组合及保持当前。resetDialog 读取工程候选并显示实例数和诊断。settings 先取工程默认，再应用模块覆盖，跳过未变项。invalidate 在修改选择时废弃旧令牌，submit 预览受影响文件、实例和接线，混用同步和异步时显示脉宽风险。必须用当前预览令牌才能提交。配置从保存后的 RTL 读回，选择只作用于本批。

reviewState 对待处理、正在审阅、已验证及有具体结论的记录分别着色前提供文字。reviewDialog 以转义文本展示原始差异、逐轮依据、疑问、建议代码与用户回复。提交时携带修订序号和已见轮次，不代替用户改代码。旧式回执未保存理由时明确说明。