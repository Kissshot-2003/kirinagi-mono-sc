# 用 Windows GDI+ 私有字体集合加载雾栀并渲染终端风格样张。
# 不安装到系统、不写注册表。
# 用法：
#   pwsh -File tests\test_windows_gdi.ps1
#   pwsh -File tests\test_windows_gdi.ps1 -Output sample.png

param(
    [string]$Output = (Join-Path $env:TEMP 'kirinagi-gdi-sample.png')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$root = Split-Path -Parent $PSScriptRoot
$dist = Join-Path $root 'dist'
$fonts = @(
    @{ Name = 'Regular'; File = 'KirinagiMonoSC-Regular.ttf' },
    @{ Name = 'Bold'; File = 'KirinagiMonoSC-Bold.ttf' }
)

$collections = @{}
foreach ($item in $fonts) {
    $path = Join-Path $dist $item.File
    if (-not (Test-Path $path)) { throw "缺少字体：$path" }
    $collection = New-Object System.Drawing.Text.PrivateFontCollection
    $collection.AddFontFile($path)
    $family = $collection.Families[0]
    Write-Host ("{0}: {1} | style={2}" -f $item.Name, $family.Name, $family.GetType().Name)
    $collections[$item.Name] = @{ Collection = $collection; Family = $family }
}

# 终端风格样张
$width = 1000
$height = 560
$bitmap = New-Object System.Drawing.Bitmap($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.Clear([System.Drawing.Color]::FromArgb(13, 17, 23))
$graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(230, 237, 243))
$muted = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(139, 148, 158))

$regular = New-Object System.Drawing.Font($collections['Regular'].Family, 18, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$bold = New-Object System.Drawing.Font($collections['Bold'].Family, 18, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$small = New-Object System.Drawing.Font($collections['Regular'].Family, 14, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)

$y = 18
$graphics.DrawString('雾栀等宽新黑 Kirinagi Mono SC · GDI+ 渲染测试', $bold, $brush, 20, $y)
$y += 44
$lines = @(
    'fn main() {',
    '    let mut total = 0;',
    '    for i in 0..10 { total += i * i; }',
    '    println!("合计 = {total}"); // 中文注释',
    '}',
    '',
    '0123456789|abcdefghij|ABCDEFGHIJ|',
    '汉字汉字汉|字汉字汉字|雾栀等宽新黑编|',
    '',
    '┌─────────┬─────────┐',
    '│ 雾栀    │ Kirinagi│',
    '├─────────┼─────────┤',
    '│ ▁▂▃▄▅▆▇█│ ░▒▓     │',
    '└─────────┴─────────┘'
)
foreach ($line in $lines) {
    $graphics.DrawString($line, $regular, $brush, 20, $y)
    $y += 25
}
$graphics.DrawString('0O 1lI rn m — 易混字符', $regular, $muted, 20, $y + 8)

# 测量等宽网格：10 个拉丁字符 vs 5 个汉字
$lf = [System.Drawing.StringFormat]::GenericTypographic
$latin = $graphics.MeasureString('0123456789', $regular, 1000, $lf).Width
$cjk = $graphics.MeasureString('汉字汉字汉', $regular, 1000, $lf).Width
Write-Host ("18px 测量：10 拉丁={0:N1}px，5 汉字={1:N1}px" -f $latin, $cjk)

$bitmap.Save($Output, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()
foreach ($entry in $collections.Values) { $entry.Collection.Dispose() }
Write-Host "已输出：$Output"
