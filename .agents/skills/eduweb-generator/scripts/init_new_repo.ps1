<#
.SYNOPSIS
    EduWeb Studio Engine 獨立 Git 倉庫一鍵初始化腳本 (PowerShell)
.DESCRIPTION
    本腳本用於將 eduweb_engine 建立為全新的獨立 Git 倉庫，並推送到您指定的遠端存儲庫，
    徹底實現與商業分析網站現有倉庫的完全解耦與獨立版本控管。
.PARAMETER RemoteUrl
    新 Git 倉庫的遠端 URL (例如: https://github.com/your-username/eduweb-studio-engine.git)
.EXAMPLE
    .\init_new_repo.ps1 -RemoteUrl "https://github.com/markyang20040112-source/eduweb-studio-engine.git"
#>

param (
    [Parameter(Mandatory=$false)]
    [string]$RemoteUrl = ""
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$curr = $ScriptDir
while ($curr -and -not (Test-Path (Join-Path $curr "generated_studios"))) {
    $parent = Split-Path -Parent $curr
    if ($parent -eq $curr -or -not $parent) { break }
    $curr = $parent
}
$EngineRoot = $curr

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " [EduWeb Studio Engine] 獨立 Git 倉庫初始化精靈" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "引擎目錄位置: $EngineRoot"

# 切換到引擎根目錄
Set-Location -Path $EngineRoot

# 檢查是否已存在 .git 目錄
if (Test-Path ".git") {
    Write-Warning "檢測到 eduweb_engine 目錄下已存在 .git 目錄。"
    $confirm = Read-Host "是否要重新初始化此倉庫？(y/N)"
    if ($confirm -ne 'y' -and $confirm -ne 'Y') {
        Write-Host "操作已取消。" -ForegroundColor Yellow
        exit 0
    }
    Remove-Item -Path ".git" -Recurse -Force
}

# 執行 Git 初始化
Write-Host ">>> 正在執行 git init ..." -ForegroundColor Green
git init -b main

# 加入所有檔案
Write-Host ">>> 正在暫存引擎代碼 (git add .) ..." -ForegroundColor Green
git add .

# 提交初版
$commitMsg = "feat: initial release of EduWeb Studio Engine (pedagogical website generator framework)"
Write-Host ">>> 正在建立初始提交 (git commit) ..." -ForegroundColor Green
git commit -m $commitMsg

# 若有提供遠端 URL
if ($RemoteUrl -ne "") {
    Write-Host ">>> 正在配置遠端存儲庫: $RemoteUrl" -ForegroundColor Green
    git remote add origin $RemoteUrl
    
    $doPush = Read-Host "是否立即推送到遠端 origin main？(Y/n)"
    if ($doPush -eq "" -or $doPush -eq 'y' -or $doPush -eq 'Y') {
        Write-Host ">>> 正在推送到遠端 (git push -u origin main) ..." -ForegroundColor Green
        git push -u origin main
        Write-Host "`n🎉 推送成功！新倉庫已建立並上線！" -ForegroundColor Green
    } else {
        Write-Host "已配置遠端，您可稍後手動執行: git push -u origin main" -ForegroundColor Yellow
    }
} else {
    Write-Host "`n✅ 本地 Git 倉庫已成功建立！" -ForegroundColor Green
    Write-Host "當您在 GitHub/GitLab 建立好空白倉庫後，請執行以下指令推向上游："
    Write-Host "  cd `"$EngineRoot`"" -ForegroundColor Cyan
    Write-Host "  git remote add origin <您的全新倉庫URL>" -ForegroundColor Cyan
    Write-Host "  git push -u origin main" -ForegroundColor Cyan
}

Write-Host "==========================================================" -ForegroundColor Cyan
