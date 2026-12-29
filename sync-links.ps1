# ~/.ai-core/sync-links.ps1
# Idempotent multi-PC bootstrap, verifier & repair script for AI Core global rules and skills.
# Wires Claude Code, Antigravity, Gemini CLI, OpenCode, Aetox, and ~/.agents/skills (no Admin required on NTFS).
# Pass -IncludeCodex only on machines where you explicitly want ~/.codex wired as well.
param(
    [switch]$IncludeCodex
)

$ErrorActionPreference = 'Stop'
$Utf8NoBom = [System.Text.UTF8Encoding]::new($false)

$HomeDir = $env:USERPROFILE
$AiCore = $PSScriptRoot
if (-not $AiCore) { $AiCore = Join-Path $HomeDir '.ai-core' }
$GlobalRules = Join-Path $AiCore 'GLOBAL_RULES.md'
$SkillsSrc = Join-Path $AiCore 'skills'
$SkillNames = @('subagent-orchestrator', 'cross-agent-delegate', 'deep-scout', 'state-handoff', 'measured-loop', 'bug-hunt', 'frontend-craft', 'project-setup')

if (-not (Test-Path -LiteralPath $GlobalRules)) {
    throw "Missing source file: $GlobalRules"
}

$DrivePrefix = Split-Path $GlobalRules -Qualifier

Write-Host "=== 1. Verifying Antigravity Plugin Manifest & HardLinks to GLOBAL_RULES.md ===" -ForegroundColor Cyan
$AgyPluginJson = Join-Path $HomeDir '.gemini\config\plugins\ai-core\plugin.json'
$AgyPluginDir = Split-Path $AgyPluginJson -Parent
if (-not (Test-Path -LiteralPath $AgyPluginDir)) {
    New-Item -ItemType Directory -Path $AgyPluginDir -Force | Out-Null
}
if (-not (Test-Path -LiteralPath $AgyPluginJson)) {
    $PluginManifest = @"
{
  "name": "ai-core",
  "displayName": "AI Core Global Rules",
  "version": "1.0.0",
  "description": "Loads ~/.ai-core/GLOBAL_RULES.md natively into Antigravity."
}
"@ + "`n"
    [System.IO.File]::WriteAllText($AgyPluginJson, $PluginManifest, $Utf8NoBom)
    Write-Host "  [CREATED] Antigravity plugin manifest: $AgyPluginJson" -ForegroundColor Yellow
} else {
    Write-Host "  [OK] Antigravity plugin manifest: $AgyPluginJson" -ForegroundColor Green
}

$HardLinkTargets = @(
    (Join-Path $HomeDir '.gemini\GLOBAL_RULES.md'),
    (Join-Path $HomeDir '.gemini\config\plugins\ai-core\rules\AGENTS.md')
)
if ($IncludeCodex) {
    $HardLinkTargets += (Join-Path $HomeDir '.codex\AGENTS.md')
}

function Repair-HardLinks([string]$Source, [string[]]$Targets) {
    $existingNorm = @()
    foreach ($line in ((& fsutil hardlink list $Source) 2>&1)) {
        $l = $line.ToString().Trim()
        if ($l.StartsWith('\')) {
            $existingNorm += ($DrivePrefix + $l).ToLowerInvariant()
        }
    }
    foreach ($target in $Targets) {
        $parent = Split-Path $target -Parent
        if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
        if ($existingNorm -contains $target.ToLowerInvariant()) {
            Write-Host "  [OK] HardLink intact: $target" -ForegroundColor Green
        } else {
            if (Test-Path -LiteralPath $target) {
                Copy-Item -LiteralPath $target -Destination "$target.bak" -Force
                [System.IO.File]::Delete($target)
            }
            New-Item -ItemType HardLink -Path $target -Target $Source | Out-Null
            Write-Host "  [FIXED] Recreated HardLink: $target -> $Source" -ForegroundColor Yellow
        }
    }
}

Repair-HardLinks $GlobalRules $HardLinkTargets
# The read-only adviser of Rule 4, as a sub-agent of Claude Code
Repair-HardLinks (Join-Path $AiCore 'agents\advisor.md') @((Join-Path $HomeDir '.claude\agents\advisor.md'))

Write-Host "`n=== 2. Verifying Global Rule Pointers (Claude, Gemini CLI, OpenCode, Aetox) ===" -ForegroundColor Cyan

# 2a. Claude Code (~/.claude/CLAUDE.md)
$ClaudeMd = Join-Path $HomeDir '.claude\CLAUDE.md'
$ClaudeDir = Split-Path $ClaudeMd -Parent
if (-not (Test-Path -LiteralPath $ClaudeDir)) { New-Item -ItemType Directory -Path $ClaudeDir -Force | Out-Null }
if (-not (Test-Path -LiteralPath $ClaudeMd)) {
    [System.IO.File]::WriteAllText($ClaudeMd, "@~/.ai-core/GLOBAL_RULES.md`n", $Utf8NoBom)
    Write-Host "  [CREATED] $ClaudeMd" -ForegroundColor Yellow
} else {
    $rawClaude = Get-Content -LiteralPath $ClaudeMd -Raw
    if ($rawClaude -match 'GLOBAL_RULES\.md') {
        Write-Host "  [OK] Claude global pointer present: $ClaudeMd" -ForegroundColor Green
    } else {
        Copy-Item -LiteralPath $ClaudeMd -Destination "$ClaudeMd.bak" -Force
        [System.IO.File]::WriteAllText($ClaudeMd, "@~/.ai-core/GLOBAL_RULES.md`n`n" + $rawClaude, $Utf8NoBom)
        Write-Host "  [UPDATED] Prepended @~/.ai-core/GLOBAL_RULES.md to $ClaudeMd (backup saved)" -ForegroundColor Yellow
    }
}

# 2b. Gemini CLI (~/.gemini/GEMINI.md)
$GeminiMd = Join-Path $HomeDir '.gemini\GEMINI.md'
if (-not (Test-Path -LiteralPath $GeminiMd)) {
    $GeminiInit = "@./GLOBAL_RULES.md`n<!-- Gemini CLI expands @./GLOBAL_RULES.md; Antigravity loads the same file natively via ~/.gemini/config/plugins/ai-core/rules/AGENTS.md -->`n"
    [System.IO.File]::WriteAllText($GeminiMd, $GeminiInit, $Utf8NoBom)
    Write-Host "  [CREATED] $GeminiMd" -ForegroundColor Yellow
} else {
    $rawGemini = Get-Content -LiteralPath $GeminiMd -Raw
    if ($rawGemini -match 'GLOBAL_RULES\.md') {
        Write-Host "  [OK] Gemini global pointer present: $GeminiMd" -ForegroundColor Green
    } else {
        Copy-Item -LiteralPath $GeminiMd -Destination "$GeminiMd.bak" -Force
        [System.IO.File]::WriteAllText($GeminiMd, "@./GLOBAL_RULES.md`n`n" + $rawGemini, $Utf8NoBom)
        Write-Host "  [UPDATED] Prepended @./GLOBAL_RULES.md to $GeminiMd (backup saved)" -ForegroundColor Yellow
    }
}

# 2c. OpenCode (~/.config/opencode/opencode.json)
$OpenCodeJson = Join-Path $HomeDir '.config\opencode\opencode.json'
$OpenCodeDir = Split-Path $OpenCodeJson -Parent
$GlobalRulesForward = ($GlobalRules -replace '\\', '/')
if (-not (Test-Path -LiteralPath $OpenCodeDir)) { New-Item -ItemType Directory -Path $OpenCodeDir -Force | Out-Null }
if (-not (Test-Path -LiteralPath $OpenCodeJson)) {
    $OcInit = "{`n  `"instructions`": [`n    `"$GlobalRulesForward`"`n  ]`n}`n"
    [System.IO.File]::WriteAllText($OpenCodeJson, $OcInit, $Utf8NoBom)
    Write-Host "  [CREATED] $OpenCodeJson" -ForegroundColor Yellow
} else {
    $rawOc = Get-Content -LiteralPath $OpenCodeJson -Raw
    if ($rawOc -match 'GLOBAL_RULES\.md') {
        Write-Host "  [OK] OpenCode instructions pointer present: $OpenCodeJson" -ForegroundColor Green
    } else {
        Copy-Item -LiteralPath $OpenCodeJson -Destination "$OpenCodeJson.bak" -Force
        $ocObj = $rawOc | ConvertFrom-Json
        if ($null -eq $ocObj.PSObject.Properties['instructions']) {
            $ocObj | Add-Member -NotePropertyName 'instructions' -NotePropertyValue @($GlobalRulesForward)
        } else {
            $ocObj.instructions = @($ocObj.instructions) + $GlobalRulesForward
        }
        $ocOut = ($ocObj | ConvertTo-Json -Depth 20) + "`n"
        [System.IO.File]::WriteAllText($OpenCodeJson, $ocOut, $Utf8NoBom)
        Write-Host "  [UPDATED] Added GLOBAL_RULES.md to $OpenCodeJson (backup saved)" -ForegroundColor Yellow
    }
}

# 2d. Aetox optional subagent rule (%APPDATA%\aetox\subagents\general.md)
$AetoxGeneral = Join-Path $env:APPDATA 'aetox\subagents\general.md'
if (Test-Path -LiteralPath $AetoxGeneral) {
    $rawAetox = Get-Content -LiteralPath $AetoxGeneral -Raw
    if ($rawAetox -match 'PROJECT_STATE\.md') {
        Write-Host "  [OK] Aetox subagent handoff rule present: $AetoxGeneral" -ForegroundColor Green
    } else {
        Copy-Item -LiteralPath $AetoxGeneral -Destination "$AetoxGeneral.bak" -Force
        $AetoxRule = "`n## Core Handoff & State Rule`n- Treat ``.context/PROJECT_STATE.md`` as **READ-ONLY** (Single-Writer Rule: only the main agent updates it).`n- End every coding/discovery run with a compact ``[HANDOFF REPORT]`` (max 20 lines, zero raw logs): Scope, Files Read/Changed, Verified Findings/Changes, Checks Run, Blockers, Recommended Next Step.`n"
        [System.IO.File]::WriteAllText($AetoxGeneral, $rawAetox.TrimEnd() + "`n" + $AetoxRule, $Utf8NoBom)
        Write-Host "  [UPDATED] Appended handoff rule to $AetoxGeneral (backup saved)" -ForegroundColor Yellow
    }
} else {
    Write-Host "  [SKIP] Aetox subagent file not found ($AetoxGeneral)" -ForegroundColor DarkGray
}

Write-Host "`n=== 3. Verifying Antigravity skills.json & Cleaning Redundant Junctions ===" -ForegroundColor Cyan
$AgySkillsJson = Join-Path $HomeDir '.gemini\config\skills.json'
$ExpectedJson = "{`n  `"entries`": [`n    {`n      `"path`": `"~/.ai-core/skills`"`n    }`n  ]`n}`n"
if (Test-Path -LiteralPath $AgySkillsJson) {
    $rawSkills = Get-Content -LiteralPath $AgySkillsJson -Raw
    if ($rawSkills -match '~/.ai-core/skills') {
        Write-Host "  [OK] Antigravity skills.json points to ~/.ai-core/skills" -ForegroundColor Green
    } else {
        Copy-Item -LiteralPath $AgySkillsJson -Destination "$AgySkillsJson.bak" -Force
        $skObj = $rawSkills | ConvertFrom-Json
        if ($null -eq $skObj.PSObject.Properties['entries']) {
            $skObj | Add-Member -NotePropertyName 'entries' -NotePropertyValue @([pscustomobject]@{ path = '~/.ai-core/skills' })
        } else {
            $skObj.entries = @($skObj.entries) + ([pscustomobject]@{ path = '~/.ai-core/skills' })
        }
        [System.IO.File]::WriteAllText($AgySkillsJson, ($skObj | ConvertTo-Json -Depth 10) + "`n", $Utf8NoBom)
        Write-Host "  [UPDATED] Added ~/.ai-core/skills to $AgySkillsJson (backup saved)" -ForegroundColor Yellow
    }
} else {
    $skParent = Split-Path $AgySkillsJson -Parent
    if (-not (Test-Path -LiteralPath $skParent)) { New-Item -ItemType Directory -Path $skParent -Force | Out-Null }
    [System.IO.File]::WriteAllText($AgySkillsJson, $ExpectedJson, $Utf8NoBom)
    Write-Host "  [CREATED] $AgySkillsJson" -ForegroundColor Yellow
}

$GeminiLooseSkills = Join-Path $HomeDir '.gemini\config\skills'
foreach ($skill in $SkillNames) {
    $redundant = Join-Path $GeminiLooseSkills $skill
    if (Test-Path -LiteralPath $redundant) {
        $item = Get-Item -LiteralPath $redundant -Force
        if ($item.LinkType -eq 'Junction') {
            [System.IO.Directory]::Delete($redundant, $false)
            Write-Host "  [CLEANED] Removed redundant Antigravity junction: $redundant" -ForegroundColor Yellow
        }
    }
}

Write-Host "`n=== 4. Verifying / Repairing Skill Directory Junctions ===" -ForegroundColor Cyan
$SkillTargetRoots = @(
    (Join-Path $HomeDir '.agents\skills'),
    (Join-Path $HomeDir '.claude\skills'),
    (Join-Path $HomeDir '.config\opencode\skills'),
    (Join-Path $HomeDir '.aetox\skills')
)
if ($IncludeCodex) {
    $SkillTargetRoots += (Join-Path $HomeDir '.codex\skills')
}

foreach ($root in $SkillTargetRoots) {
    if (-not (Test-Path -LiteralPath $root)) { New-Item -ItemType Directory -Path $root -Force | Out-Null }
    foreach ($skill in $SkillNames) {
        $src = Join-Path $SkillsSrc $skill
        $dst = Join-Path $root $skill
        $ok = $false
        if (Test-Path -LiteralPath $dst) {
            $item = Get-Item -LiteralPath $dst -Force
            if ($item.LinkType -eq 'Junction' -and ($item.Target -contains $src -or ($item.Target -replace '^\\\\\?\\','') -eq $src)) {
                $ok = $true
            }
        }
        if ($ok) {
            Write-Host "  [OK] Junction: $dst" -ForegroundColor Green
        } else {
            if (Test-Path -LiteralPath $dst) {
                if ((Get-Item -LiteralPath $dst -Force).LinkType) {
                    [System.IO.Directory]::Delete($dst, $false)
                } else {
                    Move-Item -LiteralPath $dst -Destination "$dst.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')" -Force
                }
            }
            New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
            Write-Host "  [FIXED] Junction: $dst -> $src" -ForegroundColor Yellow
        }
    }
}

Write-Host "`n=== 5. Installing Start Hooks (Claude Code, Antigravity) ===" -ForegroundColor Cyan
$Python = Get-Command python -CommandType Application -ErrorAction SilentlyContinue | Where-Object { $_.Source -notmatch 'WindowsApps' } | Select-Object -First 1
if ($Python) {
    & $Python.Source (Join-Path $AiCore 'hooks\install.py')
    if ($LASTEXITCODE -ne 0) { Write-Host "  [FAILED] Hooks were not installed; nothing was changed" -ForegroundColor Red }
} else {
    Write-Host "  [SKIP] Python 3 not found: sessions start without the project's state, all else works" -ForegroundColor DarkGray
}

Write-Host "`n=== 6. Installing Local Git Hooks (auto-repair HardLinks after git pull) ===" -ForegroundColor Cyan
$GitHooksDir = Join-Path $AiCore '.git\hooks'
if (Test-Path -LiteralPath $GitHooksDir) {
    $HookBody = "#!/bin/sh`nREPO_ROOT=`"`$(git rev-parse --show-toplevel)`"`npowershell.exe -NoProfile -ExecutionPolicy Bypass -File `"`$REPO_ROOT/sync-links.ps1`"`n"
    foreach ($hookName in @('post-merge', 'post-rewrite')) {
        $hookPath = Join-Path $GitHooksDir $hookName
        [System.IO.File]::WriteAllText($hookPath, $HookBody, $Utf8NoBom)
    }
    Write-Host "  [OK] Installed Git post-merge & post-rewrite hooks" -ForegroundColor Green
} else {
    Write-Host "  [SKIP] .git/hooks not initialized yet" -ForegroundColor DarkGray
}

Write-Host "`n=== Sync Complete ===" -ForegroundColor Cyan
