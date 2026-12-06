# 紫光同创 PDS · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 安装后验证

从此技能的安装目录打开 PowerShell。环境输入为 `$env:PDS_ROOT`（PDS 安装根目录）和该安装需要的有效许可。Python 能运行本目录的脚本即可。

```powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ('pds-rebuild-' + [guid]::NewGuid().ToString('N'))
$pds = Join-Path $env:PDS_ROOT 'bin/pds_shell.exe'
python scripts/rebuild_project.py --source examples/rebuild --work $work --script top.tcl --input rtl/top.v --input constraints/top.fdc --action Synthesize --artifact synthesize/top_syn.vm --shell $pds
```

应返回 `rebuilt`、Synthesize 完成行的判定、综合网表字节数和三个输入文件的哈希。

### 失败判定

在同一终端执行：

```powershell
python scripts/rebuild_project.py --source examples/rebuild --work $work --script top.tcl --input rtl/missing.v --action Synthesize --artifact synthesize/top_syn.vm --shell $pds
```

应返回 `blocked`，指出缺失的 `rtl/missing.v`。此时还没有启动 PDS。

## 脚本调用与判定

在本子技能目录执行以下命令。用户工程在其他目录时，将文件参数换为实际路径。[rebuild_project.py](../scripts/rebuild_project.py)

```shell
python scripts/rebuild_project.py --source examples/rebuild --work replay --script top.tcl --input rtl/top.v --input constraints/top.fdc --action Synthesize --artifact synthesize/top_syn.vm
```

`--work` 指向一个尚不存在的目录；验证其他工程时，逐个列入导出脚本使用的 RTL、IP 配置、初始化和约束等文件。脚本以该目录为工作目录重放 Tcl，在 JSON 中给出输入 SHA-256 和本轮日志。`rebuilt` 要求正常退出、出现指定原生阶段的完成行、无错误且产生指定非空文件。移交时还须比较两次构建的器件、顶层、关键资源或时序，并核对 Tcl 没有绕过清单引用原目录。

## 模式一：已有 GUI 工程

1. 在打开源工程的 **GUI 工程 Tcl Console** 中导出。以下止于综合：

```tcl
export_project_tcl {rebuild.tcl} -action synthesize
```

2. 打开 `rebuild.tcl`，从 `add_design`、`add_constraint` 和 IP 声明收集输入。再从 RTL 的 `include` 和 IP 配置的初始化文件字段补齐间接依赖。将脚本和这些文件复制到空目录，保留相对层次。
3. 在空目录的系统终端执行：

```shell
pds_shell -file rebuild.tcl
```

4. 比对两次编译日志的顶层、器件和源清单，并确认新目录内生成综合报告。若报告仍指向旧目录的源，修正脚本路径，再换一个空目录重放。

## 移交清单

- 随工程保留源 RTL、顶层、约束、IP 描述及初始化文件、复现 Tcl。对无法再生成的网表单列来源。
- 在空目录按相同入口重放后，交付源清单、目标器件、实际完成阶段和新产物。只将用户指定交付的生成物纳入归档。

## 重建时保留两类相对路径

- 将 Tcl 用到的 HDL、头文件和活动 FDC 按原相对层次放入重建目录。另查 RTL、IP 和测试台引用的初始化文件，记录它们相对的是哪个运行目录；只有 `include` 目录不能保证读入 `.mem` 或 `.hex`。
- 把源项目与目标顶层分别记入移交记录。验收映射结果时从新阶段日志取得实际输出文件名，避免把旧 `device_map/bak`、`logbackup` 或恰好同名的数据库当成重建产物。

## 案例：IDF 被恢复，初始化数据却没有进入移交包

按工程清单取 .idf，再按可编辑描述中的 file_list 和 INIT_FILE 逐级找到生成源与存储图像。公开采集工程的 rv32_imem 使用外部初始化文件；复制 IP 目录本身未必涵盖从工程根解析的相对引用。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath rv32_imem.idf -Pattern 'INIT_FILE|INIT_FORMAT|INIT_EN|pathname=' -Context 0,1
```

- **判断与复验**　分别在两份干净副本读取相同地址范围的初值，再运行用户指定的阶段。若日志写明 Synthesize 完成而指定网表缺失，先核对输出目录和阶段名，不把脚本的正常退出当作交付完成。
- **交付证据**　在重建清单中标注每个文件属于受控输入、可生成输出还是无法再生的外部依赖。
