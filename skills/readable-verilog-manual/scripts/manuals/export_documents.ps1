[CmdletBinding(DefaultParameterSetName='Export')]
param(
    [Parameter(Mandatory, ParameterSetName='Export')][string]$Directory,
    [Parameter(ParameterSetName='Export', DontShow)][guid]$WordWorkerId,
    [Parameter(Mandatory, ParameterSetName='Check')][switch]$CheckWordFolders,
    [Parameter(Mandatory, ParameterSetName='Dependencies')][switch]$CheckDependencies,
    [Parameter(ParameterSetName='Dependencies')][Parameter(ParameterSetName='Export')][ValidateSet('Auto','Word','LibreOffice')]
    [string]$Backend = $(if ($env:READABLE_VERILOG_DOC_BACKEND) { $env:READABLE_VERILOG_DOC_BACKEND } else { 'Word' })
)

$ErrorActionPreference = 'Stop'

function Format-ReadableTable($match, $widths) {
    # Markdown produces rectangular tables. Leave hand-authored spanning cells to the importer.
    $html = $match.Value
    $rows = [regex]::Matches($html, '(?is)<tr\b[^>]*>(.*?)</tr>')
    if ($rows.Count -lt 2 -or $html -match '(?i)\b(colspan|rowspan)\s*=') {
        $widths.Add(@())
        return $html
    }
    $headers = [regex]::Matches($rows[0].Groups[1].Value, '(?is)<th\b[^>]*>(.*?)</th>')
    $count = $headers.Count
    if ($count -lt 2) { $widths.Add(@()); return $html }
    $sizes = [double[]]::new($count)
    $records = @()
    $longest = 0
    foreach ($row in $rows) {
        $cells = [regex]::Matches($row.Groups[1].Value, '(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>')
        if ($cells.Count -ne $count) { $widths.Add(@()); return $html }
        $records += ,$cells
        for ($i = 0; $i -lt $count; $i++) {
            $plain = [Net.WebUtility]::HtmlDecode(($cells[$i].Groups[1].Value -replace '<[^>]*>', ''))
            $length = ($plain -replace '[^\x00-\x7f]', 'xx').Length
            $longest = [Math]::Max($longest, $length)
            $sizes[$i] = [Math]::Max($sizes[$i], [Math]::Clamp($length, 10, 42))
        }
    }
    # Long prose across many columns becomes labelled facts. Keep inline code and links intact.
    $phaseMatrix = @($headers | Where-Object { $_.Groups[1].Value -match '(?i)相位|\bphase\b' }).Count -ge 2
    if ($phaseMatrix -and ($count -gt 8 -or ($count -ge 5 -and $longest -gt 20 -and @($sizes | Where-Object { $_ -gt 16 }).Count -ge 2))) {
        $blocks = for ($rowIndex = 1; $rowIndex -lt $records.Count; $rowIndex++) {
            $cells = $records[$rowIndex]
            $label = $headers[0].Groups[1].Value
            "<h4>${label}：$($cells[0].Groups[1].Value)</h4><ul>"
            $previous = ''
            for ($i = 1; $i -lt $count; $i++) {
                $value = $cells[$i].Groups[1].Value
                if ($value.Trim() -eq '同左' -and $i -gt 1) { $value = $previous }
                $labels = @($headers[$i].Groups[1].Value)
                while ($i + 1 -lt $count -and $cells[$i+1].Groups[1].Value.Trim() -in @($value.Trim(), '同左')) {
                    $i++
                    $labels += $headers[$i].Groups[1].Value
                }
                "<li><strong>$($labels -join '、')</strong>：$value</li>"
                $previous = $value
            }
            '</ul>'
        }
        return $blocks -join [Environment]::NewLine
    }
    $total = ($sizes | Measure-Object -Sum).Sum
    $fractions = @($sizes | ForEach-Object { $_ / $total })
    $widths.Add($fractions)
    $colgroup = ($fractions | ForEach-Object { '<col width="' + [Math]::Round(100 * $_) + '%">' }) -join ''
    return $html.Replace('<table>', '<table align="center" width="100%" style="table-layout:fixed"><colgroup>' + $colgroup + '</colgroup>')
}

function Format-DocumentHtml($body) {
    # The compiled book starts with a generic title followed by the module name.
    $body = $body -replace '<h1\b[^>]*>RTL 设计规格</h1>\s*(?=<h1\b)', ''
    $number = @(0,0,0,0)
    $body = [regex]::Replace($body, '<h([234])\b[^>]*>(.*?)</h\1>', {
        param($m)
        if ($m.Groups[1].Value -eq '2') {
            $number[0]++
            $number[1] = 0
            $number[3] = 0
            return "<h2>$($number[0])　$($m.Groups[2].Value)</h2>"
        }
        if ($m.Groups[1].Value -eq '4') {
            $number[3]++
            return "<h4>$($number[0]).$($number[1]).$($number[3])　$($m.Groups[2].Value)</h4>"
        }
        $number[3] = 0
        $number[1]++
        $label = $m.Groups[2].Value -replace '^\d+\.\s+', ''
        return "<h3>$($number[0]).$($number[1])　$label</h3>"
    })
    # Markdig wraps inline/display math in delimiters for a browser math renderer.
    $body = [regex]::Replace($body, '(?s)<(div|span) class="math">\s*\\(?:\[|\()\s*(.*?)\s*\\(?:\]|\))\s*</\1>', {
        param($m)
        $math = $m.Groups[2].Value -creplace '\\times\b','×' -creplace '\\cdot\b','·' -creplace '\\leq?\b','≤' -creplace '\\geq?\b','≥'
        $math = $math -creplace '\\lfloor\b','⌊' -creplace '\\rfloor\b','⌋'
        $math = $math -creplace '\\qquad\b','　　' -creplace '\\quad\b','　'
        $math = $math -replace '_(?:\{([a-zA-Z0-9+-]+)\}|([a-zA-Z0-9]))', '<sub>$1$2</sub>'
        $math = $math -replace '\^(?:\{([a-zA-Z0-9+-]+)\}|([a-zA-Z0-9]))', '<sup>$1$2</sup>'
        $math = "<span class='formula'>$math</span>"
        if ($m.Groups[1].Value -eq 'div') {
            $number[2]++
            $tab = '<span style="mso-tab-count:1">　　　</span>'
            return "<p class='equation'>$tab$math$tab($($number[2]))</p>"
        }
        return $math
    })
    $body = $body -replace '<p><strong>(表 \d+　[^<]+)</strong></p>', '<p class="caption" style="page-break-after:avoid">$1</p>'
    $body = $body -replace '<p><strong>(图 \d+　[^<]+)</strong></p>', '<p class="caption">$1</p>'
    $body = $body -replace '<p><strong>([^<]+)</strong></p>', '<p style="page-break-after:avoid"><strong>$1</strong></p>'
    # Keep the timing introduction with the first example, and the stimulus with its picture.
    $body = $body -replace '(<h2>\d+　时序说明</h2>\s*)<p>', '$1<p style="page-break-after:avoid">'
    $body = $body -replace '<p>(?=[^<]*</p>\s*<p><img )', '<p style="page-break-after:avoid">'
    $body = $body -replace '<p>(?=波形中的阴影)', '<p style="page-break-after:avoid">'
    $body = $body -replace '<p>(?=输入：[^<]+。更新：)', '<p style="page-break-after:avoid">'
    $body = $body -replace '(<h2>\d+　边界条件与约束</h2>\s*<ul>\s*)<li>', '$1<li style="page-break-after:avoid">'
    return $body -replace '<p>(?=模型场景 |<strong>(对应功能|进入场景前|施加的输入)</strong>|图中阴影)', '<p style="page-break-after:avoid">'
}

function Set-DocumentPage($doc, $label) {
    $doc.PageSetup.TopMargin = 57
    $doc.PageSetup.BottomMargin = 57
    $doc.PageSetup.HeaderDistance = 27
    $doc.PageSetup.FooterDistance = 27
    # Word's HTML importer may choose the system CJK default despite CSS fallbacks.
    $doc.Content.Font.NameFarEast = 'Microsoft YaHei'
    $doc.Content.Font.Color = 0
    $section = $doc.Sections.Item(1)
    $header = $section.Headers.Item(1).Range
    $title = $doc.Paragraphs.First.Range.Text.Trim()
    $width = $doc.PageSetup.PageWidth - $doc.PageSetup.LeftMargin - $doc.PageSetup.RightMargin
    $header.Text = "$title"+[char]9+$label
    $header.ParagraphFormat.Alignment = 0
    $header.ParagraphFormat.TabStops.ClearAll()
    $null = $header.ParagraphFormat.TabStops.Add($width, 2)
    $header.ParagraphFormat.Borders.Item(-3).LineStyle = 1
    $footer = $section.Footers.Item(1)
    $footer.Range.Text = '第  页，共  页'
    $footer.Range.ParagraphFormat.Alignment = 2
    foreach ($field in @(@(7,66), @(2,33))) {
        $position = $footer.Range.Duplicate
        $position.Collapse(1)
        $null = $position.Move(1, $field[0])
        $null = $position.Fields.Add($position, $field[1])
    }
    foreach ($range in @($header, $footer.Range)) {
        $range.Font.NameAscii = 'Times New Roman'
        $range.Font.NameFarEast = 'Microsoft YaHei'
        $range.Font.Size = 9
        $range.Font.Color = 0
    }
}

function Add-BookFrontMatter($doc, $manual) {
    # Keep the front matter in its own section so the first design page is page 1.
    $title = $doc.Paragraphs.First.Range.Text.Trim() -split '　',2
    $english = if ($manual) { 'RTL  IMPLEMENTATION  MANUAL' } else { 'RTL  DESIGN  SPECIFICATION' }
    $chinese = if ($manual) { 'RTL 实现手册' } else { 'RTL 设计规格书' }
    $identifier = if ($title.Count -gt 1) { $title[1] } elseif ($manual) { 'Implementation and Verification' } else { 'RTL Design Specification' }
    $date = '生成日期　' + (Get-Date -Format 'yyyy-MM-dd')
    $front = @($english, $chinese, $title[0], $identifier, $date, '目　录', '') -join [char]13
    $doc.Range(0,0).InsertBefore($front)
    $doc.Range($front.Length,$front.Length).InsertBreak(2)
    $bodySection = $doc.Sections.Item(2)
    $bodySection.Headers.Item(1).LinkToPrevious = $false
    $bodySection.Footers.Item(1).LinkToPrevious = $false
    $doc.Sections.Item(1).Headers.Item(1).Range.Text = ''
    $doc.Sections.Item(1).Headers.Item(1).Range.ParagraphFormat.Borders.Enable = 0
    $doc.Sections.Item(1).Footers.Item(1).Range.Text = ''
    $numbers = $bodySection.Footers.Item(1).PageNumbers
    $numbers.RestartNumberingAtSection = $true
    $numbers.StartingNumber = 1
    $sizes = @(12, 18, 30, 20, 11, 22)
    $gaps = @(0, 18, 178, 12, 220, 0)
    for ($i=0; $i -lt $sizes.Count; $i++) {
        $r = $doc.Paragraphs.Item($i+1).Range
        $r.Style = -1 # wdStyleNormal
        $r.Font.NameAscii = 'Times New Roman'
        $r.Font.NameFarEast = 'Microsoft YaHei'
        $r.Font.Size = $sizes[$i]
        $r.Font.Bold = if ($i -in 1,2,5) { -1 } else { 0 }
        $r.Font.Color = 0
        $r.ParagraphFormat.SpaceBefore = $gaps[$i]
        $r.ParagraphFormat.SpaceAfter = 8
        $r.ParagraphFormat.LineSpacingRule = 0
        $r.ParagraphFormat.Alignment = if ($i -ge 2) { 1 } else { 0 }
        $r.ParagraphFormat.KeepWithNext = 0
        if ($i -eq 0) { $r.ParagraphFormat.Borders.Item(-3).LineStyle = 1 }
        if ($i -eq 4) { $r.ParagraphFormat.Alignment = 2 }
        if ($i -eq 5) { $r.ParagraphFormat.PageBreakBefore = -1 }
    }
    $point = $doc.Paragraphs.Item(7).Range.Duplicate
    $point.Collapse(1)
    $toc = $doc.TablesOfContents.Add($point, $true, 2, 3, $false, '', $true, $true, '', $true)
    $toc.TabLeader = 1
    $toc.Update()
    $toc.Range.Font.NameFarEast = 'Microsoft YaHei'
    $toc.Range.Font.NameAscii = 'Times New Roman'
    $toc.Range.Font.Size = 11
    $toc.Range.Font.Color = 0
    $toc.Range.ParagraphFormat.SpaceAfter = 3
    foreach ($item in $toc.Range.Paragraphs) {
        if ($item.Range.Text -match '^\d+\s') {
            $item.Range.Font.Bold = -1
            $item.Range.ParagraphFormat.SpaceBefore = 6
        }
    }
    $doc.Repaginate()
    $toc.UpdatePageNumbers()
}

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
# Keep Auto as a compatible spelling for the default backend.
if ($Backend -eq 'Auto') { $Backend = 'Word' }
$office = $null
if ($Backend -eq 'LibreOffice') {
    $office = Get-Command soffice, libreoffice -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $office -and $IsWindows) {
        foreach ($programDir in @($env:ProgramFiles, ${env:ProgramFiles(x86)}) | Where-Object { $_ }) {
            $candidate = Join-Path $programDir 'LibreOffice/program/soffice.com'
            if (Test-Path -LiteralPath $candidate -PathType Leaf) { $office = Get-Command -Name $candidate -CommandType Application; break }
        }
    }
}
if ($CheckDependencies) {
    $engines = @()
    if ($Backend -ne 'LibreOffice' -and $IsWindows -and [type]::GetTypeFromProgID('Word.Application')) {
        $engines += 'Word (COM registered)'
    }
    if ($Backend -ne 'Word' -and $office) { $engines += 'LibreOffice (executable found)' }
    if (-not $engines) {
        throw "Markdown=$renderer. No document backend found for $Backend. Check desktop Word registration on Windows, or the explicitly selected Writer executable."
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
            throw "> ERR: [Export] Desktop Word startup failed: $($_.Exception.Message). Check the current desktop session, TEMP and Word cache permissions."
        }
    }
    if ($word) {
        $word.Visible = $false
        $word.DisplayAlerts = 0
        $word.AutomationSecurity = 3
    } elseif (-not $office) {
        throw "所选导出后端不可用：$Backend"
    }
    New-Item -ItemType Directory -Path $render -ErrorAction Stop | Out-Null
    $ownsRender = $true
    foreach ($entry in $inputs) {
        $body = & $convert ([IO.File]::ReadAllText($entry.FullName))
        $isSpec = $entry.Name -eq 'spec.md' -or $entry.Name -like '*_spec.md' -or $entry.Name -like '*-spec.md'
        $isManual = $entry.Name -eq 'manual.md'
        $book = $isSpec -or $isManual
        $styled = $book -or $entry.Name -like '*.*.md' -or $body -match '<!-- source-sha256:' -or
                  ($entry.DirectoryName -ne $root -and (Test-Path -LiteralPath (Join-Path $root 'manual.md')))
        if ($styled) {
            $body = Format-DocumentHtml $body
            if ($isManual) {
                if ($body -match '<th[^>]*>(插图目录|表格目录)</th>') {
                    $body = $body -replace '<h2>(?=1　)', '<h2 style="page-break-before:always">'
                }
                $body = $body -replace '<h2>(?=([3-9]|[1-9]\d+)　(?!参考资料|结论))', '<h2 style="page-break-before:always">'
                # Keep a long instantiation with its heading and wiring instructions.
                $body = $body -replace '(?s)<h3>(?=[^<]*(?:例化|实例化)[^<]*</h3>\s*(?:<p>.*?</p>\s*)?<pre><code[^>]*>[^<]{320})', '<h3 style="page-break-before:always">'
            }
        }
        if ($body -match '(?i)<(?:script|iframe|object|embed|link|base|form)\b') { throw "手册中含有活动 HTML 元素: $($entry.Name)" }
        if ($isSpec) {
            # 已渲染波形和原始 WaveJSON 链接相邻时，打印版省去重复编码。
            $body = [regex]::Replace($body, '(?s)(<p><img [^>]+></p>\s*(?:</div>\s*)?<p><a [^>]+>WaveJSON</a></p>\s*)<pre><code class="language-wavedrom">.*?</code></pre>', '$1')
        }
        $body = [regex]::Replace($body, '(?i)<p><a href="[^"]+\.json">WaveJSON</a></p>', '')
        $pictures = [Collections.Generic.Dictionary[string,string]]::new()
        $body = [regex]::Replace($body, '<img\b[^>]*\bsrc="([^"]+)"[^>]*>', {
            param($match)
            $ref = [Net.WebUtility]::HtmlDecode($match.Groups[1].Value)
            $path = [IO.Path]::GetFullPath([Uri]::UnescapeDataString($ref), $entry.DirectoryName)
            if (-not $path.StartsWith($root + [IO.Path]::DirectorySeparatorChar) -or -not [IO.File]::Exists($path)) {
                throw "图片路径未包含在交付中: $ref"
            }
            $mime = @{'.svg'='image/svg+xml'; '.png'='image/png'; '.jpg'='image/jpeg'; '.jpeg'='image/jpeg'; '.webp'='image/webp'; '.gif'='image/gif'}[[IO.Path]::GetExtension($path).ToLowerInvariant()]
            if (-not $mime) { throw "Unsupported embedded image: $ref" }
            if ($styled -and $mime -eq 'image/svg+xml') {
                $svgText = [IO.File]::ReadAllText($path)
                if ($svgText -match '<svg\b[^>]*class="WaveDrom"') {
                    $path = Join-Path $render ([guid]::NewGuid().ToString() + '.svg')
                    [IO.File]::WriteAllText($path, ($svgText -replace '\.info\{fill:#[a-fA-F0-9]+\}', '.info{fill:#000}'))
                }
            }
            if ($word) {
                $id = 'RVGPICTURE' + [guid]::NewGuid().ToString('N')
                $pictures.Add($id, $path)
                return '<img src="' + $id + '">'
            }
            $bytes = [IO.File]::ReadAllBytes($path)
            $sizeAttributes = ''
            if ($mime -eq 'image/svg+xml') {
                $svg = [xml]::new()
                $svg.XmlResolver = $null
                $svg.Load($path)
                $dimensions = $svg.DocumentElement.GetAttribute('viewBox').Trim() -split '[,\s]+'
                if ($dimensions.Count -eq 4) {
                    $w = [double]::Parse($dimensions[2], [cultureinfo]::InvariantCulture)
                    $h = [double]::Parse($dimensions[3], [cultureinfo]::InvariantCulture)
                } else {
                    $w = [double]($svg.DocumentElement.GetAttribute('width') -replace 'px$','')
                    $h = [double]($svg.DocumentElement.GetAttribute('height') -replace 'px$','')
                }
                if ($w -le 0 -or $h -le 0) { throw "Invalid SVG dimensions: $ref" }
                $scale = [Math]::Min(1,[Math]::Min(600/$w, 820/$h))
                $w = [Math]::Max(1,[Math]::Round($w*$scale))
                $h = [Math]::Max(1,[Math]::Round($h*$scale))
                $sizeAttributes = ' width="' + $w + '" height="' + $h + '"'
            }
            return '<img src="data:' + $mime + ';base64,' + [Convert]::ToBase64String($bytes) + '"' + $sizeAttributes + ' alt="设计图">'
        })
        # 与成品使用同一目录，导入时保留 WaveJSON 等本地相对链接。
        $html = Join-Path $entry.DirectoryName ('.render-' + [guid]::NewGuid() + '.html')
        $body = [regex]::Replace($body, '<p>\s*(<img [^>]+>)\s*</p>', '<p align="center" style="text-align:center">$1</p>')
        if ($styled) {
            $body = $body -replace '(<p align="center" style="text-align:center">)(<img [^>]+>)</p>\s*<p class="caption">', '$1$2<br>'
        }
        # Keep the picture and its reading note in one paragraph in both print backends.
        $body = [regex]::Replace($body, '(?is)(<p align="center"[^>]*>)(<img [^>]*>)</p>\s*(</div>\s*)?<p>(<strong>读图(?:与效果)?</strong>(?:(?!</p>).)*?)</p>', '$1$2<br>$4</p>$3')
        $body = [regex]::Replace($body, '(?i)<p><a href="[^"]+\.json">完整激励与检查点[^<]*</a></p>', '')
        $widths = [Collections.Generic.List[object]]::new()
        $body = [regex]::Replace($body, '(?is)<table>.*?</table>', { param($m) Format-ReadableTable $m $widths })
        $style = 'body{font-family:Calibri,"Microsoft YaHei",sans-serif;font-size:11pt;color:#182331}h1,h2,h3{color:#162e48}table{border-collapse:collapse;margin:auto;width:100%;font-size:9pt}table,tr,th,td{background:transparent}th,td{text-align:center;border:1px solid #b6c2cb;padding:4px}pre,code{font-family:Consolas,"Microsoft YaHei",monospace;font-size:9pt}'
        if ($styled) {
            $style = @'
body,p,li,table,th,td,h1,h2,h3,h4,a {font-family:"Times New Roman","Microsoft YaHei";mso-fareast-font-family:"Microsoft YaHei";color:#000000}
body,p,li {font-size:11pt;line-height:17pt;margin:0 0 4pt 0}
h1,h2,h3,h4 {font-weight:bold;page-break-after:avoid;margin:11pt 0 5pt 0}
h1 {font-size:22pt;margin-top:0} h2 {font-size:16pt;margin-top:9pt} h3 {font-size:13pt;margin:6pt 0 3pt} h4 {font-size:12pt}
table {width:100%;border-collapse:collapse} th,td {font-size:10.5pt;vertical-align:middle;padding:2pt 4pt}
th {text-align:center;font-weight:bold} pre,code {font-family:Consolas,"Microsoft YaHei";font-size:10pt}
pre {margin:4pt 0 4pt 10pt;padding:6pt 8pt;line-height:14pt;background:#f4f4f4;page-break-inside:avoid}
.caption {text-align:center;font-size:10.5pt;margin:0 0 3pt}
.equation {tab-stops:center 255pt right 510pt;text-align:left;margin:4pt 0 6pt}
.formula {font-family:"Cambria Math";font-size:11pt}
'@
        }
        $finalBase = [IO.Path]::Combine($entry.DirectoryName, $entry.BaseName)
        $pendingBase = Join-Path $render ('final-' + [guid]::NewGuid())
        # Writer's HTML importer may ignore the stylesheet for table borders.
        $body = [regex]::Replace($body, '(?is)<table\b.*?</table>', {
            param($m)
            $color = if ($styled) { '#444444' } else { '#586675' }
            $tableHtml = [regex]::Replace($m.Value,'(?i)<table\b([^>]*)>',('<table$1 border="1" frame="box" rules="all" cellspacing="0" cellpadding="4" bordercolor="' + $color + '">'),1)
            return [regex]::Replace($tableHtml, '(?i)<(td|th)\b([^>]*)>', {
                param($cell)
                $attr = $cell.Groups[2].Value
                $edge = "border:0.75pt solid $color;"
                if ($attr -match 'style="') { $attr = $attr -replace 'style="', ('style="' + $edge) }
                else { $attr += ' style="' + $edge + '"' }
                return '<' + $cell.Groups[1].Value + $attr + '>'
            })
        })
        if ($word) { $body = $body -replace '<img src="(RVGPICTURE[a-f0-9]+)">', '$1' }
        [IO.File]::WriteAllText($html, "<html><head><meta charset='utf-8'><style>$style</style></head><body>$body</body></html>")
        if ($word) {
          $doc = $null
          try {
            try {
                $doc = $word.Documents.Open($html, $false, $true, $false)
            } catch {
                $openError = $_.Exception.Message
                # A Word session can refuse HTML document-open events but still import the file.
                try {
                    $doc = $word.Documents.Add()
                    $doc.Content.InsertFile($html)
                } catch {
                    throw "Documents.Open: $openError / Documents.Add + InsertFile: $($_.Exception.Message)"
                }
            }
            foreach ($picture in $pictures.GetEnumerator()) {
                $range = $doc.Content.Duplicate
                if (-not $range.Find.Execute($picture.Key)) { throw "Word 未定位图片位置：$($picture.Value)" }
                $range.Text = ''
                $range.Collapse(1) # wdCollapseStart: insert at the removed marker.
                $null = $doc.InlineShapes.AddPicture($picture.Value, $false, $true, $range)
            }
            $doc.ActiveWindow.View.Type = 3 # wdPrintView
            $doc.PageSetup.PaperSize = 7 # wdPaperA4
            $doc.PageSetup.LeftMargin = 42
            $doc.PageSetup.RightMargin = 42
            if ($styled) {
                $label = if ($isSpec) { 'RTL 设计规格' } elseif ($isManual) { 'RTL 实现手册' } else { '源码说明' }
                Set-DocumentPage $doc $label
            }
            $tableIndex = 0
            foreach ($table in $doc.Tables) {
                $table.AutoFitBehavior(2)
                $bodyWidth = $doc.PageSetup.PageWidth - $doc.PageSetup.LeftMargin - $doc.PageSetup.RightMargin
                $table.PreferredWidthType = 3 # wdPreferredWidthPoints
                $table.PreferredWidth = $bodyWidth
                $table.Rows.Alignment = 1 # wdAlignRowCenter
                $table.Range.ParagraphFormat.Alignment = 1
                $first = $table.Cell(1, 1).Range.Text.TrimEnd([char]13, [char]7)
                $specTable = $first -in @('信号', '参数', '对应功能') -and $table.Rows.First.Cells.Count -eq 3
                $weights = @()
                if ($widths.Count -eq $doc.Tables.Count) { $weights = $widths[$tableIndex] }
                $tableIndex++
                $rgb = if ($styled) { 0x444444 } else { 0x586675 }
                $bgr = (($rgb -band 255) -shl 16) -bor ($rgb -band 65280) -bor (($rgb -shr 16) -band 255)
                $table.Borders.Enable = 1
                $table.Borders.OutsideLineStyle = 1
                $table.Borders.InsideLineStyle = 1
                $table.Borders.OutsideLineWidth = if ($styled) { 4 } else { 6 }
                $table.Borders.InsideLineWidth = $table.Borders.OutsideLineWidth
                $table.Borders.OutsideColor = $bgr
                $table.Borders.InsideColor = $bgr
                $signals = $styled -and $first -eq '信号名称' -and $table.Rows.First.Cells.Count -eq 4
                if ($signals) {
                    $weights = if ($isManual) { @(0.20,0.10,0.14,0.56) } else { @(0.15,0.11,0.14,0.60) }
                } elseif ($isManual -and $first -in @('插图目录','表格目录')) {
                    $weights = @(0.68,0.32)
                } elseif ($styled -and $first -eq '项目' -and $table.Rows.First.Cells.Count -eq 2) {
                    $weights = @(0.26,0.74)
                } elseif ($specTable) {
                    $weights = if ($first -eq '对应功能') { @(0.28,0.32,0.40) } elseif ($styled) { @(0.18,0.21,0.61) } else { @(0.24,0.25,0.51) }
                }
                if ($weights.Count -gt 0 -and $weights.Count -eq $table.Rows.First.Cells.Count) {
                    $table.AutoFitBehavior(0)
                    for ($col = 1; $col -le $weights.Count; $col++) {
                        $table.Columns.Item($col).SetWidth($bodyWidth * $weights[$col-1], 0)
                    }
                }
                if ($table.Uniform -or $specTable -or $signals -or ($styled -and $weights.Count -gt 0)) {
                    if ($styled) {
                        $table.TopPadding = 2
                        $table.BottomPadding = 2
                        $table.Range.Font.Size = 10.5
                        $table.Range.ParagraphFormat.LineSpacingRule = 4 # wdLineSpaceExactly
                        $table.Range.ParagraphFormat.LineSpacing = 14.5
                        $table.Range.ParagraphFormat.SpaceAfter = 0
                        $table.Range.ParagraphFormat.SpaceBefore = 0
                        $table.Range.Cells.VerticalAlignment = 1
                        $table.Rows.First.Range.Font.Bold = -1
                        foreach ($column in $table.Columns) {
                            if ($signals -and $column.Index -le 3) { continue }
                            if ($first -in @('项目','寄存器') -and $column.Index -eq 1) { continue }
                            if ($column.Index -eq 1 -and $first -eq '信号') { continue }
                            if ($column.Index -eq 2 -and $specTable) { continue }
                            foreach ($cell in $column.Cells) { $cell.Range.ParagraphFormat.Alignment = 0 }
                        }
                        $table.Rows.First.Range.ParagraphFormat.Alignment = 1
                    }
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
                if ($styled -and $shape.Width -gt 0 -and $shape.Height -gt 0) {
                    $shape.LockAspectRatio = -1
                    $shape.Width = [Math]::Min(440, [Math]::Min(550 * $shape.Width / $shape.Height, [Math]::Max(360, $shape.Width)))
                } elseif ($shape.Width -gt 480) { $shape.LockAspectRatio=-1; $shape.Width=480 }
                $shape.Range.ParagraphFormat.Alignment = 1
                $shape.Range.ParagraphFormat.KeepTogether = -1
            }
            if ($book) { Add-BookFrontMatter $doc $isManual }
            $doc.SaveAs2("$pendingBase.doc", 0) # wdFormatDocument97
            if ($book) {
                $doc.Repaginate()
                $doc.TablesOfContents.Item(1).UpdatePageNumbers()
                $doc.Save()
                $doc.ExportAsFixedFormat("$pendingBase.pdf", 17, $false, 0, 0, 1, 1, 0, $true, $true, 1)
            } else {
                $doc.ExportAsFixedFormat("$pendingBase.pdf", 17)
            }
            $doc.Close(0)
            $doc = $null
          } catch {
            $conversionError = $_.Exception.Message
            if ($doc) {
                try { $doc.Close(0) } catch { Write-Warning "Word Close: $($_.Exception.Message)" }
            }
            throw "> ERR: [Export] Word 导出 $($entry.FullName) 失败：$conversionError。可在同一会话使用 -CheckWordFolders 检查工作目录。"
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
                Move-Item -LiteralPath $converted -Destination "$pendingBase.$ext" -Force
            }
        }
        foreach ($ext in 'doc','pdf') {
            Move-Item -LiteralPath "$pendingBase.$ext" -Destination "$finalBase.$ext" -Force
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
