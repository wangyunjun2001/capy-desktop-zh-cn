param(
    [string]$CapyPath = "$env:LOCALAPPDATA\Programs\Capy"
)

$ErrorActionPreference = "Stop"

$renderer = Join-Path $CapyPath "resources\renderer"
$shell = Join-Path $renderer "_shell.html"
$bak = Join-Path $renderer "_shell.html.bak"
$destJs = Join-Path $renderer "zh-cn-i18n.js"

if (Test-Path $bak) {
    Copy-Item $bak $shell -Force
    Write-Host "已从备份还原 _shell.html" -ForegroundColor Green
} elseif (Test-Path $shell) {
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $html = [System.IO.File]::ReadAllText($shell, $utf8NoBom)
    $cleaned = $html -replace '<script\s+src="/zh-cn-i18n\.js"[^>]*></script>', ''
    if ($cleaned -ne $html) {
        [System.IO.File]::WriteAllText($shell, $cleaned, $utf8NoBom)
        Write-Host "未找到备份文件，已直接从 _shell.html 移除脚本引用" -ForegroundColor Yellow
    } else {
        Write-Host "_shell.html 中未发现汉化脚本引用。" -ForegroundColor Yellow
    }
} else {
    Write-Warning "未找到 _shell.html：$shell"
}

if (Test-Path $destJs) {
    Remove-Item $destJs -Force
    Write-Host "已删除 $destJs" -ForegroundColor Green
}

Write-Host "`n还原完成！请彻底退出 Capy Desktop 并重新打开即可恢复英文界面。" -ForegroundColor Cyan
