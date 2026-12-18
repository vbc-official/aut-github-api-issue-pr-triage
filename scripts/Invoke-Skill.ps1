<#
.SYNOPSIS
PowerShell runner for standalone skill repository aut-github-api-issue-pr-triage.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aut-github-api-issue-pr-triage'
)

$ErrorActionPreference = 'Stop'
$SkillId = '243'
$SkillSlug = 'aut-github-api-issue-pr-triage'
$RepoUrl = 'https://github.com/vbc-official/aut-github-api-issue-pr-triage.git'

$RequiredInputs = @(
    @{ Field = 'Repository & Trigger Events'; Detail = 'Target repo (`owner/repo`) and triggers (`issues`, `pull_request`, `release`, `schedule`).' },
    @{ Field = 'Labeling & Triage Rules'; Detail = 'Path-to-label mappings, size thresholds, or issue-form field rules.' },
    @{ Field = 'Security & Fork Policy'; Detail = 'Whether external fork PRs are accepted and which labels/checks require maintainer approval.' },
    @{ Field = 'Release Notes Grouping'; Detail = '`.github/release.yml` category definitions by label and excluded labels (`chore`, `skip-changelog`).' }
)
$Checklist = @(
    '`.github/workflows/` YAML files with explicit minimal `permissions:` and `concurrency:` blocks.',
    '`.github/labeler.yml` and `.github/release.yml` configs.',
    'Zero `${{ ... }}` inline bash injection patterns, verified with `actionlint`.',
    'Idempotent sticky-comment or label update behavior verified on a test issue/PR.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Automating GitHub Issue Labeling, PR Checks, and Release Notes'
            Category = 'Workflow Automation & Scripting'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
