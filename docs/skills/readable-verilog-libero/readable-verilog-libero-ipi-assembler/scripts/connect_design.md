# connect_design.tcl

connect_design_pins 在调用方指定的 SmartDesign 中连接一组已存在的端点。generate_connected_design 单独提交原生组件生成；分离这两个入口可在所有接口连接、时钟域和地址确认后再生成。返回状态还需由 DRC、生成 HDL 与父层展开确认。
