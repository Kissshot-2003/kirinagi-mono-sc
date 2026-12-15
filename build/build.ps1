# 一键构建雾栀：裁剪 → 轮廓转换 → 合并 → 改名 → 度量 → 校验 → 样张
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$latin = 'sources\latin\Iosevka-Regular.ttf'
$cjk = 'sources\cjk\OTF\SimplifiedChinese\SourceHanSansSC-Regular.otf'

foreach ($path in @($latin, $cjk)) {
    if (-not (Test-Path $path)) { throw "缺少基础字体：$path（见 sources/README.md）" }
}

function Invoke-Step {
    param([string]$Name, [scriptblock]$Step)
    Write-Host "==> $Name" -ForegroundColor Cyan
    & $Step
    if ($LASTEXITCODE -ne 0) { throw "$Name 失败（exit $LASTEXITCODE）" }
}

Invoke-Step '裁剪汉字子集' {
    python build/subset_font.py $cjk --text-file data/common-3500.txt --text-file data/test-chars.txt --unicodes '0x3000-0x303F,0xFF01-0xFF60' --exclude-from $latin --drop-tables 'GSUB,GPOS,GDEF,BASE,vhea,vmtx' -o dist/cjk-subset.otf
}
Invoke-Step 'CFF 转 TrueType' {
    otf2ttf dist/cjk-subset.otf -o dist/cjk-subset.ttf --overwrite
}
Invoke-Step '调整汉字长宽比' {
    python build/scale_glyphs.py dist/cjk-subset.ttf -o dist/cjk-subset-scaled.ttf --scale-x 1.03 --scale-y 0.97 --cjk-only
}
Invoke-Step '切角造型' {
    python build/stylize.py dist/cjk-subset-scaled.ttf -o dist/cjk-subset-styled.ttf --threshold 30 --max-chord 240
}
Invoke-Step '合并拉丁与汉字' {
    python build/merge_fonts.py --latin $latin --cjk dist/cjk-subset-styled.ttf -o dist/merged.ttf
}
Invoke-Step '改名为雾栀' {
    python build/rename_font.py dist/merged.ttf -o dist/WuzhiMonoSC-Regular.ttf
}
Invoke-Step '统一度量' {
    python build/fix_metrics.py dist/WuzhiMonoSC-Regular.ttf
}
Invoke-Step '校验' {
    python build/validate.py dist/WuzhiMonoSC-Regular.ttf
}
Invoke-Step '生成样张' {
    python build/make_specimen.py
}

Write-Host '完成：dist\WuzhiMonoSC-Regular.ttf' -ForegroundColor Green
