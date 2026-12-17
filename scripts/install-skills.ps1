<#
.SYNOPSIS
    安装或更新 SuPrompt 仓库中的个人 Skills 到 Codex 和/或 Antigravity 目录。

.EXAMPLE
    .\scripts\install-skills.ps1
    .\scripts\install-skills.ps1 -Target both
    .\scripts\install-skills.ps1 -Target antigravity -Skill su-git-commit-push -Force
    .\scripts\install-skills.ps1 -List
#>
[CmdletBinding()]
param(
    [ValidateSet('codex', 'antigravity', 'both')]
    [string]$Target = 'codex',

    [string[]]$Skill = @(),

    [switch]$Force,

    [switch]$DryRun,

    [switch]$List
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$skillsSourceRoot = Join-Path $repoRoot 'skills'

if (-not (Test-Path -LiteralPath $skillsSourceRoot -PathType Container)) {
    throw "未找到 skills 目录：$skillsSourceRoot"
}

function Get-AvailableSkills {
    $items = Get-ChildItem -LiteralPath $skillsSourceRoot -Directory | Sort-Object Name
    $result = @()
    foreach ($dir in $items) {
        $skillFile = Join-Path $dir.FullName 'SKILL.md'
        if (Test-Path -LiteralPath $skillFile -PathType Leaf) {
            $desc = ''
            $raw = Get-Content -LiteralPath $skillFile -Encoding UTF8 -TotalCount 20
            foreach ($line in $raw) {
                if ($line -match '^\s*description:\s*(.+)$') {
                    $desc = $Matches[1].Trim().Trim('"').Trim("'")
                    break
                }
            }
            $result += [PSCustomObject]@{
                Name        = $dir.Name
                Path        = $dir.FullName
                Description = $desc
            }
        }
    }
    return $result
}

function Get-TargetRoots {
    param([string]$SelectedTarget)

    $userHome = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
    $codexRoot = if ($env:SUPROMPT_CODEX_SKILLS_DIR) {
        $env:SUPROMPT_CODEX_SKILLS_DIR
    } else {
        Join-Path $userHome '.agents\skills'
    }
    $agyRoot = if ($env:SUPROMPT_AGY_SKILLS_DIR) {
        $env:SUPROMPT_AGY_SKILLS_DIR
    } else {
        Join-Path $userHome '.gemini\config\skills'
    }

    switch ($SelectedTarget) {
        'codex'       { return @(@{ Label = 'Codex (~/.agents/skills)'; Path = $codexRoot }) }
        'antigravity' { return @(@{ Label = 'Antigravity (~/.gemini/config/skills)'; Path = $agyRoot }) }
        'both'        {
            return @(
                @{ Label = 'Codex (~/.agents/skills)'; Path = $codexRoot },
                @{ Label = 'Antigravity (~/.gemini/config/skills)'; Path = $agyRoot }
            )
        }
    }
}

$available = @(Get-AvailableSkills)
if ($available.Count -eq 0) {
    throw "skills 目录下未发现包含 SKILL.md 的有效技能：$skillsSourceRoot"
}

if ($List) {
    Write-Host "SuPrompt 可用 Skills（共 $($available.Count) 项）："
    foreach ($item in $available) {
        Write-Host ("  - {0}: {1}" -f $item.Name, $item.Description)
    }
    exit 0
}

$requestedNames = @()
foreach ($entry in $Skill) {
    foreach ($part in ($entry -split ',')) {
        $trimmed = $part.Trim()
        if ($trimmed) {
            $requestedNames += $trimmed
        }
    }
}
$requestedNames = @($requestedNames | Select-Object -Unique)

$availableByName = @{}
foreach ($item in $available) {
    $availableByName[$item.Name] = $item
}

$selectedSkills = @()
if ($requestedNames.Count -eq 0) {
    $selectedSkills = $available
} else {
    foreach ($name in $requestedNames) {
        if (-not $availableByName.ContainsKey($name)) {
            $validList = ($available | ForEach-Object { $_.Name }) -join ', '
            throw "未找到名为 '$name' 的技能。可用技能：$validList"
        }
        $selectedSkills += $availableByName[$name]
    }
}

$targets = @(Get-TargetRoots -SelectedTarget $Target)
$installedCount = 0
$updatedCount = 0
$skippedCount = 0

foreach ($targetInfo in $targets) {
    $destRoot = $targetInfo.Path
    Write-Host "目标目录 [$($targetInfo.Label)] -> $destRoot"

    if (-not $DryRun -and -not (Test-Path -LiteralPath $destRoot)) {
        New-Item -ItemType Directory -Path $destRoot -Force | Out-Null
    }

    foreach ($skillItem in $selectedSkills) {
        $srcFull = [System.IO.Path]::GetFullPath($skillItem.Path)
        $destDir = [System.IO.Path]::GetFullPath((Join-Path $destRoot $skillItem.Name))

        if ($srcFull.TrimEnd('\') -ieq $destDir.TrimEnd('\')) {
            throw "源路径与目标路径相同，已中止操作：$destDir"
        }

        $exists = Test-Path -LiteralPath $destDir
        if ($exists -and -not $Force) {
            Write-Host "  [跳过] $($skillItem.Name) 已存在（如需覆盖更新请加 -Force）：$destDir" -ForegroundColor Yellow
            $skippedCount++
            continue
        }

        if ($DryRun) {
            $action = if ($exists) { '覆盖更新' } else { '全新安装' }
            Write-Host "  [预览] 将$action $($skillItem.Name) -> $destDir"
            if ($exists) { $updatedCount++ } else { $installedCount++ }
            continue
        }

        if ($exists) {
            Remove-Item -LiteralPath $destDir -Recurse -Force
        }
        New-Item -ItemType Directory -Path $destDir -Force | Out-Null
        Get-ChildItem -LiteralPath $srcFull -Force | ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination $destDir -Recurse -Force
        }

        if ($exists) {
            Write-Host "  [已更新] $($skillItem.Name) -> $destDir" -ForegroundColor Green
            $updatedCount++
        } else {
            Write-Host "  [已安装] $($skillItem.Name) -> $destDir" -ForegroundColor Green
            $installedCount++
        }
    }
}

$prefix = if ($DryRun) { '[预览汇总]' } else { '[完成]' }
Write-Host "$prefix 新安装: $installedCount，覆盖更新: $updatedCount，跳过: $skippedCount"
if ($skippedCount -gt 0 -and -not $Force) {
    Write-Host "提示：已跳过已存在的技能目录。如需用本仓库最新版本覆盖，请追加 -Force 参数。"
}
if (-not $DryRun -and ($installedCount + $updatedCount) -gt 0) {
    Write-Host "如客户端技能列表未立即刷新，请重启 Codex 或 Antigravity。"
}
