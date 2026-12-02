[CmdletBinding(DefaultParameterSetName='Export')]
param(
    [Parameter(Mandatory, ParameterSetName='Export')][string]$Directory,
    [Parameter(ParameterSetName='Export', DontShow)][guid]$WordWorkerId,
    [Parameter(Mandatory, ParameterSetName='Check')][switch]$CheckWordFolders,
    [Parameter(Mandatory, ParameterSetName='Dependencies')][switch]$CheckDependencies,
    [Parameter(ParameterSetName='Dependencies')][Parameter(ParameterSetName='Export')][ValidateSet('Auto','Word','LibreOffice')]
    [string]$Backend = $(if ($env:READABLE_VERILOG_DOC_BACKEND) { $env:READABLE_VERILOG_DOC_BACKEND } else { 'Auto' })
)

$ErrorActionPreference = 'Stop'

function Test-WordWorkFolders {
    if (-not $IsWindows) { throw 'Word COM 需要 Windows 桌面用户环境' }
    $cache = [Environment]::GetFolderPath('InternetCache','DoNotVerify')
    $paths = @($env:TEMP, $env:TMP, [IO.Path]::GetTempPath()) | Where-Object { $_ } | Sort-Object -Unique
    if (-not $cache) { throw '当前用户无法解析 Windows InternetCache 路径' }
    $wordCache = Join-Path $cache 'Content.Word'
    foreach ($path in (@($paths) + @($cache, $wordCache))) {
        try {
            if (-not [IO.Path]::IsPathFullyQualified($path)) { throw '不是绝对路径' }
            if ($path -eq $wordCache -and -not [IO.Directory]::Exists($path)) {
                if ($CheckWordFolders) { throw '缓存子目录缺失；实际导出时将尝试创建' }
                [IO.Directory]::CreateDirectory($path) | Out-Null
            }
            $probe = Join-Path $path ('.rvg-word-' + [guid]::NewGuid() + '.tmp')
            $stream = [IO.FileStream]::new($probe, 'CreateNew', 'ReadWrite', 'None', 4096, 'DeleteOnClose')
            try { $stream.WriteByte(1); $stream.Flush() } finally { $stream.Dispose() }
        } catch {
            throw "Word 工作目录检测失败 [$path]：$($_.Exception.Message)"
        }
    }
    return $wordCache
}

if ($CheckWordFolders) {
    Write-Output ("> INFO: [Word] 当前进程的临时目录及缓存可写：" + (Test-WordWorkFolders))
    return
}
if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'Document export requires PowerShell 7 (pwsh).' }
$sample = "# Check`n`n| A | B |`n|---|---|`n| 1 | 2 |"
$markdown = Get-Command ConvertFrom-Markdown -CommandType Cmdlet -ErrorAction SilentlyContinue
$renderer = 'ConvertFrom-Markdown'
if ($markdown) {
    try {
        $convert = { param($text) (& $markdown -InputObject $text).Html }
        $preview = & $convert $sample
        if ($preview -notmatch '<h1[ >]' -or $preview -notmatch '<table>') { $markdown = $null }
    } catch { $markdown = $null }
}
if (-not $markdown) {
    $renderer = 'Markdig'
    try {
        $assembly = [IO.Path]::Combine($PSHOME, 'Markdig.Signed.dll')
        $null = [Reflection.Assembly]::LoadFrom($assembly)
        $pipeline = [Markdig.MarkdownExtensions]::UseAdvancedExtensions([Markdig.MarkdownPipelineBuilder]::new()).Build()
        $convert = { param($text) [Markdig.Markdown]::ToHtml($text, $pipeline) }
        $preview = & $convert $sample
        if ($preview -notmatch '<h1[ >]' -or $preview -notmatch '<table>') { throw 'Failed to convert the sample heading or table.' }
    } catch {
        throw "Markdown conversion failed with both ConvertFrom-Markdown and $PSHOME/Markdig.Signed.dll. Repair PowerShell 7 and rerun -CheckDependencies. $($_.Exception.Message)"
    }
}
$office = Get-Command soffice, libreoffice -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $office -and $IsWindows) {
    foreach ($programDir in @($env:ProgramFiles, ${env:ProgramFiles(x86)}) | Where-Object { $_ }) {
        $candidate = Join-Path $programDir 'LibreOffice/program/soffice.com'
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { $office = Get-Command -Name $candidate -CommandType Application; break }
    }
}
if ($CheckDependencies) {
    $engines = @()
    if ($Backend -ne 'LibreOffice' -and $IsWindows -and [type]::GetTypeFromProgID('Word.Application')) {
        $engines += 'Word (COM registered)'
    }
    if ($Backend -ne 'Word' -and $office) { $engines += 'LibreOffice (executable found)' }
    if (-not $engines) {
        throw "Markdown=$renderer. No document backend found for $Backend. Use desktop Word on Windows or install LibreOffice Writer and make soffice available."
    }
    Write-Output "Markdown=$renderer / $($engines -join ', ')"
    return
}
$root = (Resolve-Path -LiteralPath $Directory).Path
if ($IsWindows -and $Backend -ne 'LibreOffice' -and -not $PSBoundParameters.ContainsKey('WordWorkerId')) {
    # COM activation can block before Word exposes DisplayAlerts. Bound startup only;
    # large documents may take longer once the worker starts rendering.
    $id = [guid]::NewGuid()
    $ready = Join-Path $root ".render-$id"
    $start = [Diagnostics.ProcessStartInfo]::new((Join-Path $PSHOME 'pwsh.exe'))
    $start.UseShellExecute = $false
    foreach ($arg in @('-NoProfile','-NonInteractive','-File',$PSCommandPath,'-Directory',$root,
                       '-Backend',$Backend,'-WordWorkerId',$id.ToString())) { $start.ArgumentList.Add($arg) }
    $worker = [Diagnostics.Process]::Start($start)
    $clock = [Diagnostics.Stopwatch]::StartNew()
    try {
        while (-not $worker.WaitForExit(200)) {
            if ([IO.Directory]::Exists($ready)) { $worker.WaitForExit(); break }
            if ($clock.Elapsed.TotalSeconds -ge 45) {
                $worker.Kill()
                $worker.WaitForExit()
                $message = 'Word startup timed out after 45 seconds. Check the desktop for a Word work-file dialog and run -CheckWordFolders in this same session.'
                if ($Backend -eq 'Auto' -and $office) {
                    Write-Warning "$message Retrying with LibreOffice Writer."
                    & $PSCommandPath -Directory $root -Backend LibreOffice
                    return
                }
                throw $message
            }
        }
        if ($worker.ExitCode -ne 0) { throw "Document export worker exited with code $($worker.ExitCode). See the diagnostic above." }
    } finally { $worker.Dispose() }
    return
}
$inputs = @(Get-ChildItem -LiteralPath $root -Recurse -Filter '*.md' -File | Where-Object {
    -not [IO.Path]::GetRelativePath($root, $_.FullName).Replace('\','/').StartsWith('media/')
})
if (-not $PSBoundParameters.ContainsKey('WordWorkerId')) { $WordWorkerId = [guid]::NewGuid() }
$render = Join-Path $root ".render-$WordWorkerId"
$ownsRender = $false
$word = $null
$html = $null
$savedTemp = $env:TEMP
$savedTmp = $env:TMP
$exportFinished = $false
$lockedHtml = [Collections.Generic.List[string]]::new()
try {
    if ($Backend -eq 'Word' -or ($IsWindows -and $Backend -ne 'LibreOffice')) {
        try {
            Test-WordWorkFolders | Out-Null
            $word = New-Object -ComObject Word.Application
        } catch {
            if ($Backend -eq 'Word' -or -not $office) {
                throw "> ERR: [Export] $($_.Exception.Message)。请在能写入这些工作目录的桌面终端重试，或使用已安装的 LibreOffice Writer。"
            }
            Write-Warning "$($_.Exception.Message)。本次使用 LibreOffice Writer。"
        }
    }
    if ($word) {
        $word.Visible = $false
        $word.DisplayAlerts = 0
        $word.AutomationSecurity = 3
    } elseif (-not $office) {
        throw '文档导出需要可用的 Microsoft Word 或 LibreOffice Writer；请检查所选后端'
    }
    New-Item -ItemType Directory -Path $render -ErrorAction Stop | Out-Null
    $ownsRender = $true
    foreach ($entry in $inputs) {
        $body = & $convert ([IO.File]::ReadAllText($entry.FullName))
        if ($body -match '(?i)<(?:script|iframe|object|embed|link|base|form)\b') { throw "手册中含有活动 HTML 元素: $($entry.Name)" }
        if ($entry.Name -eq 'spec.md' -or $entry.BaseName -like '*spec*') {
            # 已渲染波形和原始 WaveJSON 链接相邻时，打印版省去重复编码。
            $body = [regex]::Replace($body, '(?s)(<p><img [^>]+></p>\s*(?:</div>\s*)?<p><a [^>]+>WaveJSON</a></p>\s*)<pre><code class="language-wavedrom">.*?</code></pre>', '$1')
        }
        $body = [regex]::Replace($body, '(?i)<p><a href="[^"]+\.json">WaveJSON</a></p>', '')
        $body = [regex]::Replace($body, '<img\b[^>]*\bsrc="([^"]+)"[^>]*>', {
            param($match)
            $ref = [Net.WebUtility]::HtmlDecode($match.Groups[1].Value)
            $path = [IO.Path]::GetFullPath([Uri]::UnescapeDataString($ref), $entry.DirectoryName)
            if (-not $path.StartsWith($root + [IO.Path]::DirectorySeparatorChar) -or -not [IO.File]::Exists($path)) {
                throw "图片路径未包含在交付中: $ref"
            }
            $uri = [Uri]::new($path).AbsoluteUri
            return '<img src="' + $uri + '" alt="设计图">'
        })
        # 与成品使用同一目录，导入时保留 WaveJSON 等本地相对链接。
        $html = Join-Path $entry.DirectoryName ('.render-' + [guid]::NewGuid() + '.html')
        $body = [regex]::Replace($body, '<p>\s*(<img [^>]+>)\s*</p>', '<p align="center" style="text-align:center">$1</p>')
        $body = $body.Replace('<table>', '<table align="center" width="100%">')
        $style = 'body{font-family:Calibri,"Microsoft YaHei",sans-serif;font-size:11pt;color:#182331}h1,h2,h3{color:#162e48}table{border-collapse:collapse;margin:auto;width:100%;font-size:9pt}table,tr,th,td{background:transparent}th,td{text-align:center;border:1px solid #b6c2cb;padding:4px}pre,code{font-family:Consolas,"Microsoft YaHei",monospace;font-size:9pt}'
        [IO.File]::WriteAllText($html, "<html><head><meta charset='utf-8'><style>$style</style></head><body>$body</body></html>")
        $base = [IO.Path]::Combine($entry.DirectoryName, $entry.BaseName)
        if ($word) {
          $doc = $null
          try {
            try {
                $doc = $word.Documents.Open($html, $false, $true, $false)
            } catch {
                $openError = $_.Exception.Message
                if ($office -and $Backend -eq 'Auto') { throw }
                # A Word session can refuse HTML document-open events but still import the file.
                try {
                    $doc = $word.Documents.Add()
                    $doc.Content.InsertFile($html)
                } catch {
                    throw "Documents.Open: $openError / Documents.Add + InsertFile: $($_.Exception.Message)"
                }
            }
            $doc.ActiveWindow.View.Type = 3 # wdPrintView
            $doc.PageSetup.PaperSize = 7 # wdPaperA4
            $doc.PageSetup.LeftMargin = 42
            $doc.PageSetup.RightMargin = 42
            foreach ($table in $doc.Tables) {
                $table.AutoFitBehavior(2)
                $bodyWidth = $doc.PageSetup.PageWidth - $doc.PageSetup.LeftMargin - $doc.PageSetup.RightMargin
                $table.PreferredWidthType = 3 # wdPreferredWidthPoints
                $table.PreferredWidth = $bodyWidth
                $table.Rows.Alignment = 1 # wdAlignRowCenter
                $table.Range.ParagraphFormat.Alignment = 1
                $first = $table.Cell(1, 1).Range.Text.TrimEnd([char]13, [char]7)
                $specTable = $first -in @('信号', '参数', '对应功能') -and $table.Rows.First.Cells.Count -eq 3
                if ($specTable) {
                    # Word can mark an imported rectangular HTML table as nonuniform.
                    $table.AutoFitBehavior(0)
                    $weights = if ($first -eq '对应功能') { @(0.28,0.32,0.40) } else { @(0.24,0.25,0.51) }
                    for ($col = 1; $col -le 3; $col++) {
                        $table.Columns.Item($col).SetWidth($bodyWidth * $weights[$col-1], 0)
                    }
                }
                if ($table.Uniform -or $specTable) {
                    $table.Rows.First.HeadingFormat = -1
                    $table.Rows.First.Range.ParagraphFormat.KeepWithNext = -1
                    $table.Rows.AllowBreakAcrossPages = 0
                }
                $shading = $table.Range.Cells.Shading
                $shading.Texture = 0
                $shading.ForegroundPatternColor = -16777216 # wdColorAutomatic
                $shading.BackgroundPatternColor = -16777216
            }
            foreach ($shape in $doc.InlineShapes) {
                if ($shape.Type -eq 4) { $shape.LinkFormat.SavePictureWithDocument=$true; $shape.LinkFormat.BreakLink() }
                if ($shape.Width -gt 480) { $shape.LockAspectRatio=-1; $shape.Width=480 }
                $shape.Range.ParagraphFormat.Alignment = 1
            }
            $doc.SaveAs2("$base.doc", 0) # wdFormatDocument97
            $doc.ExportAsFixedFormat("$base.pdf", 17) # wdExportFormatPDF
            $doc.Close(0)
            $doc = $null
          } catch {
            $conversionError = $_.Exception.Message
            if ($doc) {
                try { $doc.Close(0) } catch { Write-Warning "Word Close: $($_.Exception.Message)" }
            }
            if ($Backend -eq 'Word' -or -not $office) {
                throw "> ERR: [Export] Word 导出 $($entry.FullName) 失败：$conversionError。可在同一会话使用 -CheckWordFolders 检查工作目录。"
            }
            Write-Warning "Word 导出失败，改用 LibreOffice Writer：$conversionError"
            try { $word.Quit() } catch { Write-Warning "Word Quit: $($_.Exception.Message)" }
            $word = $null
          }
        }
        if (-not $word) {
            $env:TEMP = $render
            $env:TMP = $render
            $profile = [Uri]::new((Join-Path $render 'lo-profile')).AbsoluteUri
            foreach ($filter in ('doc:MS Word 97','pdf:writer_pdf_Export')) {
                $ext = $filter.Split(':')[0]
                & $office.Source "-env:UserInstallation=$profile" --headless --convert-to $filter --outdir $render $html | Out-Host
                $converted = Join-Path $render ([IO.Path]::GetFileNameWithoutExtension($html) + ".$ext")
                if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $converted -PathType Leaf)) { throw "LibreOffice 转换失败: $filter" }
                Move-Item -LiteralPath $converted -Destination "$base.$ext" -Force
            }
        }
        try { Remove-Item -LiteralPath $html } catch [IO.IOException] { $lockedHtml.Add($html) }
        $html = $null
    }
    $exportFinished = $true
} finally {
    $cleanupErrors = @()
    if ($word) {
        try { $word.Quit() } catch { $cleanupErrors += $_.Exception.Message }
    }
    $env:TEMP = $savedTemp
    $env:TMP = $savedTmp
    if ($html) { $lockedHtml.Add($html) }
    foreach ($path in $lockedHtml) {
        try {
            if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path }
        } catch { $cleanupErrors += $_.Exception.Message }
    }
    if ($ownsRender -and [IO.Path]::GetDirectoryName($render) -eq $root -and [IO.Path]::GetFileName($render).StartsWith('.render-')) {
        try { Remove-Item -LiteralPath $render -Recurse -Force } catch { $cleanupErrors += $_.Exception.Message }
    }
    if ($cleanupErrors) {
        $details = $cleanupErrors -join [Environment]::NewLine
        if ($exportFinished) { throw $details }
        Write-Warning $details
    }
}
