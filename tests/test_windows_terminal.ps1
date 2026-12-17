# 在 Windows Terminal 中临时安装雾栀并做真实渲染实测，截图后自动清理。
#
# 流程：临时安装字体到当前用户 → 写入 WT 片段（独立测试配置）→ 新窗口启动 → 截图 → 清理。
# 不会改动现有的 Windows Terminal settings.json，也不会保留字体安装痕迹。
#
# 用法：
#   pwsh -NoProfile -File tests\test_windows_terminal.ps1
#   pwsh -NoProfile -File tests\test_windows_terminal.ps1 -Output C:\temp\wt.png
#   pwsh -NoProfile -File tests\test_windows_terminal.ps1 -KeepOpen   # 保留窗口与字体供手工检查

param(
    [string]$Output = (Join-Path $env:TEMP 'kirinagi-wt-sample.png'),
    [int]$WaitSeconds = 6,
    [switch]$KeepOpen
)

$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class WtTestWin32 {
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr lParam);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(IntPtr hWnd, StringBuilder sb, int max);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int cmd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint msg, IntPtr w, IntPtr l);
    [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint msg, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr result);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
    public static IntPtr FindWindowByClass(string cls, string titlePart) {
        IntPtr found = IntPtr.Zero;
        EnumWindows((h, l) => {
            if (!IsWindowVisible(h)) return true;
            var c = new StringBuilder(256); GetClassName(h, c, c.Capacity);
            if (c.ToString() != cls) return true;
            var t = new StringBuilder(512); GetWindowText(h, t, t.Capacity);
            if (t.ToString().IndexOf(titlePart, StringComparison.OrdinalIgnoreCase) >= 0) { found = h; return false; }
            return true;
        }, IntPtr.Zero);
        return found;
    }
    public static void BroadcastFontChange() {
        IntPtr result;
        SendMessageTimeout(new IntPtr(0xffff), 0x001D, IntPtr.Zero, IntPtr.Zero, 0x0002, 1000, out result);
    }
}
'@
[void][WtTestWin32]::SetProcessDPIAware()

$root = Split-Path -Parent $PSScriptRoot
$dist = Join-Path $root 'dist'
$fontSpecs = @(
    @{ Value = 'Kirinagi Mono SC (TrueType)';     File = 'KirinagiMonoSC-Regular.ttf' },
    @{ Value = 'Kirinagi Mono SC Bold (TrueType)'; File = 'KirinagiMonoSC-Bold.ttf' }
)
$fontDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$fontKey = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
$fragmentDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows Terminal\Fragments\KirinagiFontTest'
$fragmentPath = Join-Path $fragmentDir 'kirinagi-test.json'
$profileGuid = '{7b0e7c1e-6d0a-4c0e-9d3a-4b8f2c6a1e57}'
$profileName = 'Kirinagi Font Test'
$windowName = 'KirinagiFontTest'
$tabTitle = 'Kirinagi WT Test'
$sampleScript = Join-Path $env:TEMP 'kirinagi-wt-sample.ps1'
$createdFontFiles = @()
$createdRegistryValues = @()
$windowHandle = [IntPtr]::Zero

$sample = @'
$ErrorActionPreference = 'SilentlyContinue'
$esc = [char]27
Write-Host ''
Write-Host '  雾栀等宽新黑 Kirinagi Mono SC · Windows Terminal 实测' -ForegroundColor Cyan
Write-Host '  ──────────────────────────────────────────────────────' -ForegroundColor DarkGray
Write-Host ''
Write-Host '  fn main() {' -ForegroundColor Gray
Write-Host '      let mut total = 0;' -ForegroundColor Gray
Write-Host '      for i in 0..10 { total += i * i; }' -ForegroundColor Gray
Write-Host '      println!("合计 = {total}"); // 中文注释' -ForegroundColor Gray
Write-Host '  }' -ForegroundColor Gray
Write-Host ''
Write-Host '  0123456789|abcdefghij|ABCDEFGHIJ|' -ForegroundColor White
Write-Host '  汉字汉字汉|字汉字汉字|雾栀等宽新黑编|' -ForegroundColor White
Write-Host '  0123456789|abcdefghij|ABCDEFGHIJ|' -ForegroundColor DarkGray
Write-Host ''
Write-Host '  ┌──────────┬──────────┬──────────┐' -ForegroundColor Yellow
Write-Host '  │ 雾栀等宽新黑 │ Kirinagi │  Mono SC │' -ForegroundColor Yellow
Write-Host '  ├──────────┼──────────┼──────────┤' -ForegroundColor Yellow
Write-Host '  │ 等宽网格 │ 01234567 │ 89abcdef │' -ForegroundColor Yellow
Write-Host '  │ 框线连续 │ ──│──┼── │ ░▒▓█ ▁▂▃ │' -ForegroundColor Yellow
Write-Host '  └──────────┴──────────┴──────────┘' -ForegroundColor Yellow
Write-Host ''
Write-Host ("  {0}[1mBold 粗体：雾栀等宽新黑 Kirinagi 0123456789{0}[0m" -f $esc) -ForegroundColor White
Write-Host ("  {0}[31m红{0}[32m绿{0}[33m黄{0}[34m蓝{0}[35m紫{0}[36m青{0}[0m  ░░▒▒▓▓██" -f $esc)
Write-Host ''
Write-Host '  0O 1lI rn m — 易混字符 / 标点：，。、；：？！“”‘’（）【】《》' -ForegroundColor Gray
Write-Host '  制表：├─┤ ┏━┓ ┃ ┗━┛ ╭─╮ ╰─╯ ╱╲ ╳' -ForegroundColor Gray
Write-Host ''
Start-Sleep -Seconds 900
'@

function Broadcast-FontChange {
    [WtTestWin32]::BroadcastFontChange()
}

function Invoke-Cleanup {
    if ($KeepOpen) { return }
    if ($windowHandle -ne [IntPtr]::Zero) {
        [void][WtTestWin32]::PostMessage($windowHandle, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero)
        Start-Sleep -Milliseconds 600
    }
    if (Test-Path $fragmentPath) { Remove-Item $fragmentPath -Force -ErrorAction SilentlyContinue }
    if (Test-Path $fragmentDir) {
        if (-not (Get-ChildItem $fragmentDir -Force -ErrorAction SilentlyContinue)) {
            Remove-Item $fragmentDir -Force -ErrorAction SilentlyContinue
        }
    }
    foreach ($value in $createdRegistryValues) {
        Remove-ItemProperty -Path $fontKey -Name $value -ErrorAction SilentlyContinue
    }
    foreach ($file in $createdFontFiles) {
        Remove-Item $file -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path $sampleScript) { Remove-Item $sampleScript -Force -ErrorAction SilentlyContinue }
    Broadcast-FontChange
}

try {
    foreach ($spec in $fontSpecs) {
        $src = Join-Path $dist $spec.File
        if (-not (Test-Path $src)) { throw "缺少字体：$src，请先运行 build\build.ps1" }
    }

    # 1. 临时安装到当前用户字体目录（不写系统字体目录）
    New-Item -ItemType Directory -Force -Path $fontDir | Out-Null
    New-Item -Path $fontKey -Force | Out-Null
    $existing = (Get-ItemProperty -Path $fontKey).PSObject.Properties | Where-Object { $_.Name -notmatch '^PS' }
    foreach ($spec in $fontSpecs) {
        $dest = Join-Path $fontDir $spec.File
        $hadValue = $existing | Where-Object { $_.Name -eq $spec.Value }
        if ($hadValue) { continue }
        Copy-Item (Join-Path $dist $spec.File) $dest -Force
        $createdFontFiles += $dest
        New-ItemProperty -Path $fontKey -Name $spec.Value -Value $dest -PropertyType String -Force | Out-Null
        $createdRegistryValues += $spec.Value
        Write-Host ("临时安装：{0}" -f $spec.Value)
    }
    Broadcast-FontChange
    Start-Sleep -Milliseconds 800

    # 2. 写入独立 WT 片段（不动用户 settings.json）
    New-Item -ItemType Directory -Force -Path $fragmentDir | Out-Null
    Set-Content -Path $sampleScript -Value $sample -Encoding utf8BOM
    $fragment = [ordered]@{
        profiles = @(
            [ordered]@{
                name = $profileName
                guid = $profileGuid
                commandline = "powershell.exe -NoLogo -NoExit -ExecutionPolicy Bypass -File `"$sampleScript`""
                font = [ordered]@{ face = 'Kirinagi Mono SC'; size = 16 }
                colorScheme = 'One Half Dark'
                tabTitle = $tabTitle
                suppressApplicationTitle = $true
                intenseTextStyle = 'all'
                padding = '12'
                startingDirectory = $root
                hidden = $false
            }
        )
    } | ConvertTo-Json -Depth 8
    Set-Content -Path $fragmentPath -Value $fragment -Encoding UTF8
    Write-Host ("写入 WT 片段：{0}" -f $fragmentPath)
    # 通知正在运行的 Windows Terminal 重新加载设置（只更新时间戳，不改动 settings.json 内容）
    $settingsPath = Join-Path $env:LOCALAPPDATA 'Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json'
    if (Test-Path $settingsPath) {
        (Get-Item $settingsPath).LastWriteTime = Get-Date
        Start-Sleep -Milliseconds 2500
    }

    # 3. 启动新窗口
    $wt = Get-Command wt.exe -ErrorAction SilentlyContinue
    if (-not $wt) { throw '未找到 wt.exe，Windows Terminal 未安装。' }
    Start-Process -FilePath $wt.Source -ArgumentList "-w $windowName new-tab --profile `"$profileName`"" | Out-Null

    # 4. 等待窗口出现
    $deadline = (Get-Date).AddSeconds(20)
    while ((Get-Date) -lt $deadline) {
        $h = [WtTestWin32]::FindWindowByClass('CASCADIA_HOSTING_WINDOW_CLASS', 'Kirinagi')
        if ($h -ne [IntPtr]::Zero) { $windowHandle = $h; break }
        Start-Sleep -Milliseconds 400
    }
    if ($windowHandle -eq [IntPtr]::Zero) {
        throw '未找到 Windows Terminal 测试窗口（片段可能未被加载，或窗口标题不匹配）。'
    }
    Write-Host ("找到 WT 窗口：0x{0:X}" -f $windowHandle.ToInt64())

    # 5. 调整到固定位置并前置，等待渲染
    [void][WtTestWin32]::ShowWindow($windowHandle, 9)
    [void][WtTestWin32]::SetWindowPos($windowHandle, [IntPtr]::Zero, 80, 60, 1180, 760, 0x0040)
    [void][WtTestWin32]::SetForegroundWindow($windowHandle)
    Start-Sleep -Seconds $WaitSeconds

    # 6. 截图
    $rect = New-Object WtTestWin32+RECT
    [void][WtTestWin32]::GetWindowRect($windowHandle, [ref]$rect)
    $w = $rect.Right - $rect.Left
    $h = $rect.Bottom - $rect.Top
    Write-Host ("窗口区域：{0},{1} {2}x{3}" -f $rect.Left, $rect.Top, $w, $h)
    $bmp = New-Object System.Drawing.Bitmap($w, $h)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($rect.Left, $rect.Top, 0, 0, (New-Object System.Drawing.Size($w, $h)))
    $g.Dispose()
    $outDir = Split-Path -Parent $Output
    if ($outDir -and -not (Test-Path $outDir)) { New-Item -ItemType Directory -Force -Path $outDir | Out-Null }
    $bmp.Save($Output, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Host ("已输出截图：{0}" -f $Output)
}
finally {
    Invoke-Cleanup
    if (-not $KeepOpen) { Write-Host '已清理：关闭测试窗口、移除 WT 片段与临时字体安装。' }
}
