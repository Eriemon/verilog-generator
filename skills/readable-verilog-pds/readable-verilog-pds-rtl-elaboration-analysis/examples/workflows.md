# 紫光同创 PDS · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 安装后验证

从此技能的安装目录打开 PowerShell。准备 `$env:PDS_ROOT` 和该安装使用的有效许可。示例在临时目录分别产生成功与失败的原生编译日志。

```powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ('pds-elab-' + [guid]::NewGuid().ToString('N'))
Copy-Item -LiteralPath examples/compile -Destination $work -Recurse
$pds = Join-Path $env:PDS_ROOT 'bin/pds_shell.exe'
Push-Location $work
try { & $pds -file compile.tcl *> compile.log } finally { Pop-Location }
python scripts/analyze_compile.py "$work/compile.log"
```

应返回 `compiled`，并保留工具给出的警告。

### 失败判定

在同一终端执行：

```powershell
$src = Get-Content -Raw -Encoding utf8 "$work/top.v"
$bad = $src -replace '(q\s*<=\s*)d;', '$1;'
if ($bad -ceq $src) { throw '未找到示例中的寄存器采样赋值' }
Set-Content -LiteralPath "$work/top.v" -Value $bad -Encoding utf8
Push-Location $work
try { & $pds -file compile.tcl *> invalid.log } finally { Pop-Location }
python scripts/analyze_compile.py "$work/invalid.log"
```

应返回 `failed`。从 `first_error` 读日志行、原生诊断及源位置，检查临时副本中 `q <= ;` 缺失的右操作数。

## 脚本调用与判定

在本子技能目录执行以下命令。用户工程在其他目录时，将文件参数换为实际路径。[analyze_compile.py](../scripts/analyze_compile.py)

```shell
python scripts/analyze_compile.py compile-console.log
```

输入单次编译日志或单独的 Compile 阶段日志。脚本返回全部带严重度前缀的诊断、日志行号及 `first_error`；警告仍保留供审查。`compiled` 要求有明确完成动作且无错误。截断日志返回 `incomplete`。修复后重跑相同顶层和输入清单，把前后两条结果与对应源行一并交付。

## 用缺失模块走一遍

1. 已有日志时直接读取；需要复现时，在含 `top.pds` 的工程目录运行：

```shell
pds_shell -project top.pds -run compile > compile-console.log 2>&1
```

2. 在工程目录用以下 PowerShell 查询找出第一条错误及前后文，再定位实例和模块声明。

```powershell
Select-String -Path compile-console.log -Pattern '^\s*E:|\bERROR\b' -Context 2,3 | Select-Object -First 1
Get-ChildItem -Recurse -File -Include *.v,*.sv | Select-String -Pattern '\bsample_fifo\b'
```

3. 若只有实例没有声明，从 IP 配置生成包装文件；若有声明但编译日志没读该文件，补入设计源集；若已读入，比较区分大小写的模块名及条件编译分支。
4. 用同一条 compile 命令复验。交付原诊断、实例位置、定义位置或缺失输入、变更和复验结果。

## 确认诊断属于哪个设计

- 从本轮 Compile 日志记录实际顶层、报错文件和父实例，再与工程源集核对。若工程名、输出目录名和顶层名不同，以工具实际展开的模块为准。
- 定义能在仓库中搜到、编译仍报缺失时，先核对该文件是否被当前 PDS 源集读取，再核对条件编译、库及模块名大小写。请勿将另一目标下的同名文件直接加入当前工程。

## 案例：定义存在，包含文件来自另一个目标

先按 .pds 工程中列出的文件、IP 和 IP 源项重建活动源集，再从 IDF 的 file_list/source 查生成模块和它依赖的头文件。公开采集工程还检查 HDL 中的 include 及包含目录；只搜索 module 名容易漏掉这一层。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath ArrayAcquisition.pds -Pattern '_file|_ip_source_item|_ip '
```

- **判断与复验**　若两份目标工程都含同名的初始化参数文件，记录实际使用的路径，再定位失败实例的参数覆盖。在相同器件、编译根和包含目录下只替换一份文件复跑。
- **交付证据**　只有 Compile 完成标记与首个独立错误都核对过，才能区分“修复完成”和“首次错误改变”。
