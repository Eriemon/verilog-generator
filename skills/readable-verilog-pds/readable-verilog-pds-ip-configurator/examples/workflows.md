# 紫光同创 PDS · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 同步 FIFO：生成、功能验证与综合

在本技能安装目录打开 PowerShell。输入为有效 PDS 许可、`$env:PDS_ROOT`（含 Logos DRM Based FIFO 的 PDS 安装根目录）和 `$env:XSIM_BIN`（含 xelab.bat 与 xsim.bat 的目录）。新建工作目录，不需要已有 IDF。

```powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ('pds-fifo-' + [guid]::NewGuid().ToString('N'))
python scripts/create_fifo.py --pds-root $env:PDS_ROOT --output "$work/ip"
if ($LASTEXITCODE -ne 0) { throw 'IP 生成失败，请查看生成器的第一条错误' }
python scripts/verify_fifo.py --pds-root $env:PDS_ROOT --xsim-bin $env:XSIM_BIN --work $work
```

`generated` 表明生成和参数读回通过；`verified` 要求功能自检、ADS 综合与产物核对全部通过。保留 `$work` 下的 `prj/fifo_capture/fifo_capture.pds` 和同目录 Tcl，给下一项作为输入。

### 失败判定

在同一终端故意要求写地址位宽为 10。应返回 `mismatch`，指出期望 10、实际 9。

```powershell
python scripts/check_idf.py "$work/ip/sample_fifo.idf" --expect "WR_DEPTH_WIDTH=10" --wrapper "$work/ip/sample_fifo.v"
```

## 模型配置

1. [create_fifo.py](../scripts/create_fifo.py) 从模型参数目录读取名称、支持系列及默认值，创建新实例描述并调用生成器。项目器件为 Logos PGL100H、FBG900、-6。读写数据宽度均为 32，读写地址位宽均为 9，对应 512 个字。
2. 同时设置 `FIFO_TYPE=SYN_FIFO`、关闭独立读写时钟、启用等宽读写。采用高有效同步复位，关闭附加输出寄存器。接近满、空阈值分别为 508 和 4。用 [check_idf.py](../scripts/check_idf.py) 比较生成后保存的参数。
3. 从生成 IDF 的 `file_list/source/file` 读取实际综合源清单。使用最终模块声明和[具名端口封装](rtl/fifo_capture.v)核对接口，避免将例化模板、仿真台或预取变体加入综合。

## 功能与综合验收

- [verify_fifo.py](../scripts/verify_fifo.py) 使用目标族的功能库和原样生成的 IP 展开[自检台](tb/tb_fifo_capture.v)。封装在满时屏蔽写使能，空时屏蔽读使能，两路输出记录上升沿实际接受的事务。
- 连续写入 512 个不同的 32 位字，在满时再尝试一次写入，随后逐字读空，最后尝试空读。只有完整 PASS 行出现且模拟器正常退出才进入综合。
- XSim 在展开时指定默认时标和厂商功能库。若改用其他模拟器出现空敏感表警告、数据全零或首字错位，需定位片选、复位及读出采样沿；不得用替换后的行为模型作为原 IP 的验证结果。
- 检查 `sim/simulate.txt`、综合日志、`fifo_capture_syn.vm` 和 `fifo_capture_syn.adf`。失败时保留工作目录用于定位。

## 接入含多个 IP 的工程

- 对每个实例分别列出配置描述、生成的顶层包装、综合源清单和初始化数据。即使目录中已有例化模板，也要检查实际模块声明是否有完整端口。
- 若同时交付综合和仿真文件清单，先确定当前任务需要的文件集；对同名模块只编入选中的实现或功能模型。

## 无厂商环境时，先验证保存的 FIFO 参数

在技能目录，用[最小 IDF 字段样例](fifo_readback.idf)练习读取实例的实际参数键。它仅供本地解析，不是可供 IP Compiler 生成的完整描述符。

```shell
python scripts/check_idf.py examples/fifo_readback.idf --expect WR_DATA_WIDTH=16 --expect RD_DATA_WIDTH=16
python scripts/check_idf.py examples/fifo_readback.idf --expect WR_DATA_WIDTH=32 --expect RD_DATA_WIDTH=16
```

预期分别是 `matched` 与 `mismatch`；后者只应列出写口宽度。若 IDF 值正确而上层仍报端口错配，用 `--wrapper` 先核对实际模块名，再对照 wrapper 的端口、父实例的位宽和生成日志。真实工程还要核对 `header` 下的器件、封装、速度级及初始化文件。公开阵列采集工程使用 `fpga/Prj/cpu_memory/rv32_imem/rv32_imem.idf` 记录 ROM 的器件和初始化路径；ROM、FIFO 所需的参数键按各自 IDF 读取。

## 另一种原生实例：由目录生成乘法器

本节验证通用入口的参数发现和生成结果。运行条件是可用的 PDS IP Compiler 与包含该模型的安装。目标、数据宽度和模型路径仅用于本演练。从本技能根目录执行：

```powershell
$model = Join-Path $env:PDS_ROOT 'ip/module_ip/ipml_flex_apm/ipml_flex_apm_eval/ipml_mult'
$tool = Join-Path $env:PDS_ROOT 'bin/ip_generate.exe'
$out = Join-Path ([IO.Path]::GetTempPath()) ('ip-check-' + [guid]::NewGuid())
python scripts/generate_from_catalog.py --model "$model" --output "$out" --generator "$tool" --family Logos --device PGL100H --package FBG900 --speedgrade=-6 --instance product --set ASIZE=12 --set BSIZE=10
```

检查 `status=generated`、保存的 ASIZE/BSIZE、`target_mismatches` 和 `missing_sources`。把 ASIZE 改为 1 并另取一个新目录时，该模型的下限检查应拒绝本次生成。此用例验证原生生成与源清单，乘法数值和流水延迟应另用与该核配置一致的模型验证。[通用生成脚本](../scripts/generate_from_catalog.py)
