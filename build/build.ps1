# 一键构建雾栀：裁剪 → 轮廓转换 → 长宽比 → 切角 → 合并 → 改名 → 度量 → 校验 → 样张
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

# 基础字体来源：换基底时只需改这里
$latinSources = @{
    Regular = 'sources\latin\Iosevka-Regular.ttf'
    Medium  = 'sources\latin\Iosevka-Medium.ttf'
    Bold    = 'sources\latin\Iosevka-Bold.ttf'
}
$cjkSources = @{
    Regular = 'sources\cjk-glow\GlowSansSC-Normal-Book.otf'
    Medium  = 'sources\cjk-glow\GlowSansSC-Normal-Medium.otf'
    Bold    = 'sources\cjk-glow\GlowSansSC-Normal-Bold.otf'
}
$styles = @(
    @{ Name = 'Regular'; Weight = 400; StyleZh = '常规' },
    @{ Name = 'Medium';  Weight = 500; StyleZh = '中等' },
    @{ Name = 'Bold';    Weight = 700; StyleZh = '粗体' }
)

function Invoke-Step {
    param([string]$Label, [scriptblock]$Step)
    Write-Host "==> $Label" -ForegroundColor Cyan
    & $Step
    if ($LASTEXITCODE -ne 0) { throw "$Label 失败（exit $LASTEXITCODE）" }
}

foreach ($style in $styles) {
    $name = $style.Name
    $tag = $name.ToLower()
    $latin = $latinSources[$name]
    $cjk = $cjkSources[$name]

    foreach ($path in @($latin, $cjk)) {
        if (-not (Test-Path $path)) { throw "缺少基础字体：$path（见 sources/README.md）" }
    }

    Invoke-Step "裁剪汉字子集（$name）" {
        python build/subset_font.py $cjk --text-file data/general-standard-8105.txt --text-file data/test-chars.txt --unicodes '0x3000-0x303F,0xFF01-0xFF60' --exclude-from $latin --drop-tables 'GSUB,GPOS,GDEF,BASE,vhea,vmtx' -o "dist/cjk-$tag-subset.otf"
    }
    Invoke-Step "CFF 转 TrueType（$name）" {
        otf2ttf "dist/cjk-$tag-subset.otf" -o "dist/cjk-$tag-subset.ttf" --overwrite
    }
    Invoke-Step "调整汉字长宽比（$name）" {
        python build/scale_glyphs.py "dist/cjk-$tag-subset.ttf" -o "dist/cjk-$tag-scaled.ttf" --scale-x 1.03 --scale-y 0.834 --center-y 318 --cjk-only
    }
    Invoke-Step "几何化造型（$name）" {
        python build/geometrize.py "dist/cjk-$tag-scaled.ttf" -o "dist/cjk-$tag-styled.ttf" --tolerance 8
    }
    Invoke-Step "合并拉丁与汉字（$name）" {
        python build/merge_fonts.py --latin $latin --cjk "dist/cjk-$tag-styled.ttf" -o "dist/merged-$tag.ttf"
    }
    Invoke-Step "改名（$name）" {
        python build/rename_font.py "dist/merged-$tag.ttf" -o "dist/KirinagiMonoSC-$name.ttf" --style $name --style-zh $($style.StyleZh) --postscript "KirinagiMonoSC-$name" --weight-class $($style.Weight)
    }
    Invoke-Step "统一度量（$name）" {
        python build/fix_metrics.py "dist/KirinagiMonoSC-$name.ttf"
    }
    Invoke-Step "对齐框线（$name）" {
        python build/align_boxdrawing.py "dist/KirinagiMonoSC-$name.ttf"
    }
    Invoke-Step "清理字形标志（$name）" {
        python build/clean_glyf_flags.py "dist/KirinagiMonoSC-$name.ttf"
    }
    Invoke-Step "校验（$name）" {
        python build/validate.py "dist/KirinagiMonoSC-$name.ttf"
    }
}

Invoke-Step '生成样张' {
    python build/make_specimen.py
}
Invoke-Step '打包发布版' {
    python build/package_release.py
}

Write-Host '完成：dist\KirinagiMonoSC-Regular.ttf、dist\KirinagiMonoSC-Medium.ttf、dist\KirinagiMonoSC-Bold.ttf' -ForegroundColor Green
