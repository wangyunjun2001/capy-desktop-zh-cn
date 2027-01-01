param(
    [string]$CapyPath = "$env:LOCALAPPDATA\Programs\Capy",
    [string]$ZhCnPak = ""
)

$ErrorActionPreference = "Stop"

$renderer = Join-Path $CapyPath "resources\renderer"
$shell = Join-Path $renderer "_shell.html"
$bak = Join-Path $renderer "_shell.html.bak"
$srcJs = Join-Path $PSScriptRoot "zh-cn-i18n.js"
$destJs = Join-Path $renderer "zh-cn-i18n.js"
$tag = '<script src="/zh-cn-i18n.js" defer=""></script>'

if (-not (Test-Path $srcJs)) {
    throw "未找到 zh-cn-i18n.js，请确保在项目目录内运行此脚本。"
}

if (-not (Test-Path $shell)) {
    throw "未找到 Capy Desktop 渲染入口：$shell`n请通过 -CapyPath 指定你的 Capy 安装目录。"
}

# 检查是否有残留进程
$running = Get-Process -Name "Capy" -ErrorAction SilentlyContinue
if ($running) {
    Write-Warning "检测到 Capy Desktop 正在运行。安装完成后请彻底退出（含系统托盘图标）并重新打开。"
}

# 仅在不存在备份时创建原始备份，防止多次运行覆盖干净的原文件
if (-not (Test-Path $bak)) {
    Copy-Item $shell $bak -Force
    Write-Host "已备份原始文件: $bak" -ForegroundColor Green
} else {
    Write-Host "已存在原始备份，跳过备份: $bak" -ForegroundColor Yellow
}

# 复制汉化脚本
Copy-Item $srcJs $destJs -Force
Write-Host "已安装汉化脚本: $destJs" -ForegroundColor Green

# 注入 script 标签（幂等操作）
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$html = [System.IO.File]::ReadAllText($shell, $utf8NoBom)

if ($html -match 'zh-cn-i18n\.js') {
    Write-Host "_shell.html 已包含汉化脚本引用，无需重复注入。" -ForegroundColor Yellow
} else {
    if ($html -notmatch '</body>') {
        throw "_shell.html 中未找到 </body> 标签，已中止注入以保证安全。"
    }
    $newHtml = $html.Replace('</body>', "$tag</body>")
    [System.IO.File]::WriteAllText($shell, $newHtml, $utf8NoBom)
    Write-Host "已将汉化脚本注入到: $shell" -ForegroundColor Green
}

# 可选：安装 Chromium 简体中文语言包，使 Electron 原生菜单（role 菜单）显示中文
$localesDir = Join-Path $CapyPath "locales"
$zhPak = Join-Path $localesDir "zh-CN.pak"
$zhMarker = "$zhPak.capy-zh"
if (Test-Path $localesDir) {
    if (-not (Test-Path $zhPak)) {
        $candidates = @()
        if ($ZhCnPak) { $candidates += $ZhCnPak }
        $candidates += @(
            "$env:LOCALAPPDATA\Programs\antigravity\locales\zh-CN.pak",
            "$env:LOCALAPPDATA\Programs\DeepSeek Harness\locales\zh-CN.pak",
            "$env:LOCALAPPDATA\Programs\Qoder\locales\zh-CN.pak",
            "$env:LOCALAPPDATA\Programs\OCS Desktop\locales\zh-CN.pak"
        )
        $enPak = Join-Path $localesDir "en-US.pak"
        foreach ($c in $candidates) {
            if (Test-Path $c) {
                $zhSize = (Get-Item $c).Length
                $enSize = if (Test-Path $enPak) { (Get-Item $enPak).Length } else { $zhSize }
                $hdr = [System.IO.File]::ReadAllBytes($c)[0..3]
                if ($hdr[0] -eq 5 -and [Math]::Abs($zhSize - $enSize) -le $enSize * 0.05) {
                    Copy-Item $c $zhPak -Force
                    Set-Content -Path $zhMarker -Value "installed-by-capy-desktop-zh-cn" -Encoding utf8
                    Write-Host "已安装原生菜单中文语言包: $zhPak" -ForegroundColor Green
                    break
                }
            }
        }
    } else {
        Write-Host "已存在中文语言包: $zhPak" -ForegroundColor Yellow
    }
}

# 主进程原生菜单汉化（可逆修改 app.asar，自动备份 app.asar.bak）
$asarScript = Join-Path $PSScriptRoot "patch-asar.py"
if (Test-Path $asarScript) {
    $py = Get-Command python -ErrorAction SilentlyContinue
    if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
    if ($py) {
        $pyArgs = @($asarScript, "--capy-path", $CapyPath)
        if ($py.Name -eq "py.exe") { $pyArgs = @("-3") + $pyArgs }
        & $py.Name @pyArgs
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "主进程菜单汉化未成功，请确认 Capy Desktop 已彻底退出后重新运行 install.ps1。"
        }
    } else {
        Write-Warning "未检测到 Python，已跳过主进程菜单汉化；其余汉化已安装。"
    }
}

Write-Host "`n安装完成！请彻底退出 Capy Desktop（包括右下角托盘图标）并重新打开。" -ForegroundColor Cyan
