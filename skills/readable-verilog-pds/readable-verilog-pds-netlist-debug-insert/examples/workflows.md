# 紫光同创 PDS · 实际探针配置与不匹配反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 安装后验证

在本技能安装目录打开 PowerShell。准备有效 PDS 许可与 `$env:PDS_ROOT`。将 `$env:PDS_FIFO_PROJECT` 设为已综合 FIFO 工程文件的路径，即 `prj/fifo_capture/fifo_capture.pds`。只交接工程与网表数据，本技能自带所有执行脚本。

```powershell
$project = (Resolve-Path -LiteralPath $env:PDS_FIFO_PROJECT).Path
$prj = Split-Path -Parent $project
$fic = Join-Path $prj 'transactions.fic'
python scripts/create_fic.py --project $project --clock-port i_clk --probe-port o_write_accepted --probe-port o_read_accepted --depth 1024 --output $fic --build-tcl "$prj/fifo_capture.tcl" --pds-root $env:PDS_ROOT
```

应返回 `inserted`、两位探针的顺序、实际采样时钟和新映射数据库。原始工程与插核工程分别放在同级目录。再次验收时从新工程副本开始。

### 失败判定

故意指定不存在的顶层输出。应返回 `blocked`，指出找不到该输出的缓冲器，不创建 FIC。

```powershell
python scripts/create_fic.py --project $project --clock-port i_clk --probe-port o_missing --output "$prj/missing.fic"
```

## 解析、插入与验收

1. [create_fic.py](../scripts/create_fic.py) 读取工程器件与综合顶层，检查对应的 ADF 和结构 Verilog 网表。从顶层时钟输入缓冲器的输出和两个输出缓冲器的输入取得实际内部网名，再核对每个网的寄存器 Q 和 CLK。端口缺失、被合并、跨时钟域或匹配不唯一时停止。
2. 按请求顺序绑定探针位，生成新 FIC 并读回时钟、深度及位映射。对于内部层次、总线或不同的时钟缓冲，应在 Fabric Inserter 中加载实际综合 ADF，使用 `ins_list_nets` 取得可连接网及编号，再用 `ins_set_net` 连接并保存。
3. 传入 `--build-tcl` 后脚本在新同级目录重放源工程的线性综合 Tcl。输入相对路径须在该目录中保持可解析，原 Tcl 须只有一次顶层编译且最后为综合。用 `add_fic` 在编译前登记本次配置，最后执行 `dev_map`。
4. 原生插核和映射完成、日志无错误、生成非空映射数据库才返回 `inserted`。单独运行 [check_fic.py](../scripts/check_fic.py) 可检查已有配置。配置读回、插核映射和板上抓波分别使用各自的证据。

5. 需要分析开销时，比较相同工程插核前后的 Device Map 资源报告（例如 `device_map/*.dmr`）中的 DRM、寄存器和 LUT。探针宽度乘深度只给出原始采样位数；FIFO 本身也使用 DRM，不能把插核后的总资源都归给调试核。

## 区分可复用输入与运行产物

- 能打开历史 FIC 只说明配置可读。换顶层、重生成 IP 或更改综合选项后，须对当前 VM/ADF 重新解析并核对每个探针位。运行结果中应保存本轮映射数据库和插核完成记录。

## 案例：数据与触发通道共用时，位索引仍要逐位核对

若 FIC 的 dataEqualsTrigger 为真，检查被选 unit 的 triggerChannel 位图；为假时检查 dataChannel。将配置中的每个 PORT.BIT 对到当前网表的具体 NET，避免只凭探针数量相同就判定匹配。

在本技能目录运行，工程输入替换为本轮文件的路径：

```shell
python scripts/check_fic.py probes.fic --unit 0
```

- **判断与复验**　用同一端口的两位互换做反例。期望检查器报出两处映射差异，而采样深度仍可匹配。接着从本轮 Device Map 日志核实插入动作；仅打开 .fic 或读取字段不足以证明核已进入实现。
- **交付证据**　交付三个层次的证据：保存的 FIC、绑定的工程输入、含插核动作的本轮日志。
