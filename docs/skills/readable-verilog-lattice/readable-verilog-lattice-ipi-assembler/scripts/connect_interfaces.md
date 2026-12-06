# connect_interfaces.tcl

connect_interfaces 接收在当前 Propel 工程中定位的 master、slave 接口名，校验非空且不同，再调用 Builder 原生命令。连接返回后须由原生验证、时钟复位检查和地址映射检查验收。
