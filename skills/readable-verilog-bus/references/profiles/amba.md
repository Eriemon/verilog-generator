# AMBA 接口族
指定具体规范版次、两端角色、所选可选信号及互操作对象。[Arm AMBA 规范目录](https://www.arm.com/architecture/system-architectures/amba/amba-specifications) · [Arm 历代 AMBA 协议](https://www.arm.com/architecture/system-architectures/amba/amba-4)

## AMBA
家族名需要进一步选型：寄存器配置看 APB 或 AXI4-Lite；存储器映射看 AHB/AXI；流数据看 AXI-Stream；一致性看 ACE/CHI；调试与功耗接口分别查 ATB/LPI。先核对现有对端与版本，再选择下列条目。

详细设计：[AMBA](amba/amba.md)

## APB; APB2; APB3; APB4; APB5
区分 requester/completer，先 SETUP（PSEL=1、PENABLE=0）后 ACCESS（PENABLE=1）。存在 PREADY 时只在 ACCESS 且 ready 有效时完成；等待期间保持规定的请求字段。按版次核对 PREADY、PSLVERR、PSTRB、PPROT 与扩展信号。
验收：连续访问同一外设需回到 SETUP；插入等待再完成写入，确认寄存器只更新一次；在合法完成拍检查错误响应。

详细设计：[APB](amba/apb.md) · [APB2](amba/apb2.md) · [APB3](amba/apb3.md) · [APB4](amba/apb4.md) · [APB5](amba/apb5.md)

## AHB; AHB-Lite; AHB5
分离地址/控制相位与上一事务的数据相位。HTRANS 区分 IDLE/BUSY/NONSEQ/SEQ，按 HREADY/HREADYOUT 的互连关系推进流水；确认 HSIZE、HBURST、对齐与 HRESP。AHB-Lite 单管理端接口与经典多管理端仲裁、响应能力分别约定。
验收：相邻读写不同地址，在数据相位插入等待，检查返回数据和错误始终归属正确地址；按选定规范验证 ERROR 响应序列。

详细设计：[AHB](amba/ahb.md) · [AHB-Lite](amba/ahb-lite.md) · [AHB5](amba/ahb5.md)

## ASB
旧 AMBA 系统先取得所用版本、仲裁器和从设备时序。明确主控交接、地址/数据阶段和 BWAIT/BERROR 等响应采样。用连续传输、等待和仲裁切换验证；不复用 AHB-Lite 的信号解释。

详细设计：[ASB](amba/asb.md)

## AXI
先选存储器映射或流接口，再确认 AXI3/4/5、Lite、Stream 的版次及可选能力。确认读写角色、实际通道及对端接口文档。

详细设计：[AXI](amba/axi.md)

## AXI3
存储器映射五通道独立握手。按 ID 跟踪地址、数据与响应；核对 WID 和对端是否支持写数据交错，确认突发、排序和 outstanding 上限。验收：不同 ID 等待、读写并发和最后一拍停顿。

详细设计：[AXI3](amba/axi3.md)

## AXI4 | AXI4-MM
分别定义 AW/W/B/AR/R 的 VALID/READY、载荷和复位行为；生产端发送 VALID 不以 READY 为前置条件，停顿时保持有效载荷。地址与写数据可先后到达；明确 ID 顺序、LEN/SIZE/BURST、LAST、WSTRB、4 KiB 边界与允许的未完成事务数。
验收：先 W 后 AW、独立背压、最后一拍停顿、窄传输和响应回压。按实际握手次数记账。

详细设计：[AXI4](amba/axi4.md)

## AXI4-Lite | AXI-Lite
单拍存储器映射。AW 和 W 仍是独立通道；只在已配对接受地址和数据后执行一次写副作用，随后保持 BVALID/BRESP 直到响应握手。读地址、读数据同理。确认 WSTRB 与寄存器的字节写语义。
验收：两种到达顺序、长时间 BREADY=0、部分字节写和读数据停顿。Lite 接口不自动意味着对端永远只有一笔 outstanding。

详细设计：[AXI4-Lite](amba/axi4-lite.md)

## AXI5; AXI5-Lite
先确认完整 AXI5 或 Lite 配置及端点声明的能力。在对应的存储器映射基线上列出实际启用的扩展，例如原子事务或相关属性；逐项核对请求类型、响应与顺序。只对双方共同支持的扩展产生激励，额外检查互操作降级和非法访问。

详细设计：[AXI5](amba/axi5.md) · [AXI5-Lite](amba/axi5-lite.md)

## AXI-Stream | AXIS; AXI4-Stream; AXI5-Stream
一次传输发生在采样沿 TVALID 与 TREADY 同时有效；按实施配置核对 TDATA、TKEEP/TSTRB、TLAST、TID、TDEST、TUSER。包边界和字节位置随当前拍保持，确认是否有可选字段或固定接收能力。
验收：首拍停顿、末拍停顿、尾拍部分字节、零气泡连续包；停顿期间不得先行递增消费计数或覆盖载荷。

详细设计：[AXI-Stream](amba/axi-stream.md) · [AXI4-Stream](amba/axi4-stream.md) · [AXI5-Stream](amba/axi5-stream.md)

## ACE; ACE-Lite; ACE5; ACE5-Lite
明确一致性域、缓存属性和端点支持的事务。完整 ACE 核对 snoop 地址、响应及数据通道，Lite 端点按其 I/O 一致性角色确定可发事务和被探测能力。验收：共享行、失效、脏数据响应与屏障的可观察顺序，配合实际一致性互连模型。

详细设计：[ACE](amba/ace.md) · [ACE-Lite](amba/ace-lite.md) · [ACE5](amba/ace5.md) · [ACE5-Lite](amba/ace5-lite.md)

## CHI
明确 Issue 版次、RN/HN/SN 类型、链路与节点角色、REQ/RSP/DAT/SNP 通道和 credit。按事务 ID 建模完成、重试、数据返回和 snoop 响应。验收：credit 耗尽后恢复、不同返回顺序和并发访问同一缓存行。

详细设计：[CHI](amba/chi.md)

## ATB
调试 trace 链路确认数据宽度、trace ID、有效字节数、反压与 flush 握手。验收：接收不就绪时保持待传输数据；flush 与最后一笔 trace 同时到达时按选定规范完成。

详细设计：[ATB](amba/atb.md)

## LPI; Q-Channel; P-Channel
Q-Channel 明确静止请求、接受、拒绝与活动指示；P-Channel 明确请求的功耗状态及应答。核对信号极性、时钟域及唤醒顺序。验收：忙时拒绝、空闲后接受、唤醒期间有新事务。

详细设计：[LPI](amba/lpi.md) · [Q-Channel](amba/q-channel.md) · [P-Channel](amba/p-channel.md)

## CXS
芯片间流接口按实际版本明确发送与接收方向、激活/去激活、credit、flit 格式和边带。检查对端未激活时禁止传输、耗尽 credit 停发及链路重启。

详细设计：[CXS](amba/cxs.md)

## DTI; LTI
DTI 可在 TBU 缓存翻译结果，需处理失效与在途请求竞争；LTI 把返回结果用于对应事务，不缓存跨事务翻译。分别核对请求者与服务端、关联标识、权限故障和完成条件。

详细设计：[DTI](amba/dti.md) · [LTI](amba/lti.md)
