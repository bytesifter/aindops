# ================================================================
# @component: aind-localenv/scripts/host-govern
# @desc:      本地主机清理入口——解析入参（本次输入 > 声明面 > 兜底）、
#              判定平台与提权、读取 catalog、分派机制；观测 → 执行 → 留痕。
#              单次运行内全自动，删除边界永不越出声明。
# @type:      impl
# ================================================================

[CmdletBinding()]
param(
    [string]$Action,
    [string]$Profile,
    [int]$AgeDays,
    [switch]$HighRisk,
    [string[]]$DenyList,
    [string[]]$UnknownRoots,
    [string[]]$ExtraPaths,
    [int]$UnknownMinBytes,
    [int]$ScanDepth,
    [int]$MaxSuggestions,
    [int]$SubtreeCap,
    [int]$FileCap,
    [int]$SubtreeSeconds,
    [string[]]$ProbeRoots,
    [int]$ProbeDepth,
    [int]$ProbeBudgetSeconds,
    [string]$DataRoot,
    [string]$AppDatabase,
    [int]$AppActiveWindowDays,
    [string]$CatalogPath,
    [string]$DeclarationPath,
    [string]$Platform,
    [datetime]$Now,
    [switch]$Quiet
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
. (Join-Path $here 'lib/catalog.ps1')
. (Join-Path $here 'lib/config.ps1')
. (Join-Path $here 'lib/platform.ps1')
. (Join-Path $here 'lib/json.ps1')
. (Join-Path $here 'lib/probe.ps1')
. (Join-Path $here 'lib/scan.ps1')
. (Join-Path $here 'lib/app.ps1')
. (Join-Path $here 'lib/clean.ps1')
. (Join-Path $here 'lib/migrate.ps1')
. (Join-Path $here 'lib/special.ps1')
. (Join-Path $here 'lib/report.ps1')

$explicit = @{}
if ($PSBoundParameters.ContainsKey('Action')) { $explicit.Action = $Action }
if ($PSBoundParameters.ContainsKey('Profile')) { $explicit.Profile = $Profile }
if ($PSBoundParameters.ContainsKey('AgeDays')) { $explicit.AgeDays = $AgeDays }
if ($PSBoundParameters.ContainsKey('HighRisk')) { $explicit.HighRisk = [bool]$HighRisk }
if ($PSBoundParameters.ContainsKey('DenyList')) { $explicit.DenyList = @($DenyList) }
if ($PSBoundParameters.ContainsKey('UnknownRoots')) { $explicit.UnknownRoots = @($UnknownRoots) }
if ($PSBoundParameters.ContainsKey('ExtraPaths')) { $explicit.ExtraPaths = @($ExtraPaths) }
if ($PSBoundParameters.ContainsKey('UnknownMinBytes')) { $explicit.UnknownMinBytes = $UnknownMinBytes }
if ($PSBoundParameters.ContainsKey('ScanDepth')) { $explicit.ScanDepth = $ScanDepth }
if ($PSBoundParameters.ContainsKey('MaxSuggestions')) { $explicit.MaxSuggestions = $MaxSuggestions }
if ($PSBoundParameters.ContainsKey('SubtreeCap')) { $explicit.SubtreeCap = $SubtreeCap }
if ($PSBoundParameters.ContainsKey('FileCap')) { $explicit.FileCap = $FileCap }
if ($PSBoundParameters.ContainsKey('SubtreeSeconds')) { $explicit.SubtreeSeconds = $SubtreeSeconds }
if ($PSBoundParameters.ContainsKey('ProbeRoots')) { $explicit.ProbeRoots = @($ProbeRoots) }
if ($PSBoundParameters.ContainsKey('ProbeDepth')) { $explicit.ProbeDepth = $ProbeDepth }
if ($PSBoundParameters.ContainsKey('ProbeBudgetSeconds')) { $explicit.ProbeBudgetSeconds = $ProbeBudgetSeconds }
if ($PSBoundParameters.ContainsKey('DataRoot')) { $explicit.DataRoot = $DataRoot }
if ($PSBoundParameters.ContainsKey('AppDatabase')) { $explicit.AppDatabase = $AppDatabase }
if ($PSBoundParameters.ContainsKey('AppActiveWindowDays')) { $explicit.AppActiveWindowDays = $AppActiveWindowDays }

if (-not $PSBoundParameters.ContainsKey('DeclarationPath')) {
    # 声明面：新名 aindops.yaml 优先；旧名 andops.yaml 兼容读（产品更名 AINDops 过渡期）
    $DeclarationPath = Join-Path (Get-Location).Path '.opencode/aindops.yaml'
    if (-not (Test-Path -LiteralPath $DeclarationPath)) {
        $legacyDecl = Join-Path (Get-Location).Path '.opencode/andops.yaml'
        if (Test-Path -LiteralPath $legacyDecl) {
            Write-Warning '声明面 andops.yaml 已更名 aindops.yaml（本版兼容读取；请迁移到新名）'
            $DeclarationPath = $legacyDecl
        }
    }
}
if (-not $PSBoundParameters.ContainsKey('Now')) { $Now = Get-Date }
if (-not $PSBoundParameters.ContainsKey('Platform')) { $Platform = Get-HostCleanPlatform }

$config = Resolve-HostCleanConfig -Explicit $explicit -DeclarationPath $DeclarationPath
$values = $config.values
$action = [string]$values.Action
$elevated = Test-HostCleanElevated

$supported = ($Platform -eq 'windows')
$reason = $null
if (-not $supported) { $reason = '不支持的操作系统：' + $Platform + '（v1 仅 Windows）' }

if (-not $PSBoundParameters.ContainsKey('CatalogPath')) {
    $CatalogPath = Get-HostCleanCatalogPath -OsName $Platform -Kind $action -SkillRoot (Split-Path -Parent $here)
}

$catalog = @{ path = $CatalogPath; entries = @(); rejected = @() }
if ($supported) {
    $catalog = Read-HostCleanCatalog -Path $CatalogPath -Kind $action
}

$scan = Invoke-HostCleanScan -Platform $Platform -Entries @($catalog.entries) -Config $values -Now $Now

$boundary = New-Object System.Collections.ArrayList
foreach ($entry in @($catalog.entries)) {
    if ($null -eq $entry) { continue }
    if ([string]$entry.mechanism -eq 'app-reclaim') { continue }
    if (-not [string]::IsNullOrWhiteSpace([string]$entry.target)) {
        [void]$boundary.Add([string]$entry.target)
    }
}
foreach ($extra in @($values.ExtraPaths)) {
    if (-not [string]::IsNullOrWhiteSpace([string]$extra)) { [void]$boundary.Add([string]$extra) }
}

# 产物目录在动作执行前就要确定：app 动作的回滚脚本与候选证据要落到同一数据根。
$dataDir = $values.DataRoot
if (-not [IO.Path]::IsPathRooted($dataDir)) {
    $dataDir = Join-Path (Get-Location).Path $dataDir
}
$dataDir = Join-Path $dataDir $env:COMPUTERNAME
[void](New-Item -ItemType Directory -Path $dataDir -Force)
$rollbackDir = Join-Path $dataDir 'rollback'

$cleanRun = $null
$runSection = $null
if ($action -eq 'migrate') {
    # scan 只负责观测；迁移所需的 destination / verify / rollback 由 catalog 条目补齐。
    $entryByTarget = @{}
    foreach ($entry in @($catalog.entries)) {
        if ($null -ne $entry) { $entryByTarget[[string]$entry.target] = $entry }
    }
    $migrateCandidates = New-Object System.Collections.ArrayList
    foreach ($candidate in @($scan.candidates)) {
        $target = [string]$candidate.target
        $entry = $entryByTarget[$target]
        $destination = ''
        $verify = ''
        $rollback = ''
        if ($null -ne $entry) {
            $destination = [string]$entry.destination
            $verify = [string]$entry.verify
            $rollback = [string]$entry.rollback
        }
        [void]$migrateCandidates.Add([pscustomobject]@{
                domain      = [string]$candidate.domain
                scope       = [string]$candidate.scope
                target      = $target
                source      = $target
                destination = $destination
                verify      = $verify
                rollback    = $rollback
                mechanism   = [string]$candidate.mechanism
                param       = [string]$candidate.param
                risk        = [string]$candidate.risk
                elevated    = [string]$candidate.elevated
            })
    }
    $migrateRun = Invoke-HostMigrate -Candidates @($migrateCandidates.ToArray()) -Config $values `
        -Now $Now -Action $action -Profile $values.Profile -Elevated $elevated `
        -HighRisk ([bool]$values.HighRisk) -DenyList @($values.DenyList)
    $runSection = [ordered]@{
        actions = @($migrateRun.actions)
        totals  = $migrateRun.totals
    }
} else {
    $cleanRun = Invoke-HostCleanClean -Candidates @($scan.candidates) -Boundary $boundary.ToArray() `
        -Config $values -Now $Now -Action $action -Profile $values.Profile -Elevated $elevated -HighRisk ([bool]$values.HighRisk) `
        -RollbackDir $rollbackDir
    $runSection = [ordered]@{
        actions = @($cleanRun.actions)
        totals  = $cleanRun.totals
    }
}

$hasAppEntry = @($catalog.entries | Where-Object { $null -ne $_ -and [string]$_.mechanism -eq 'app-reclaim' }).Count -gt 0
$sqliteAccessor = $null
if ($hasAppEntry) {
    $detected = Get-HostCleanSqliteAccessor
    if ($null -ne $detected) { $sqliteAccessor = [string]$detected.kind }
}

$result = [ordered]@{
    schema       = 'aind-localenv/result/1'
    host         = $env:COMPUTERNAME
    platform     = $Platform
    supported    = $supported
    reason       = $reason
    generated_at = $Now.ToString('o')
    action       = $action
    profile      = $values.Profile
    age_days     = $values.AgeDays
    elevated     = $elevated
    config       = [ordered]@{ values = $values; sources = $config.sources; warnings = @($config.warnings) }
    catalog      = [ordered]@{ path = $catalog.path; total = @($catalog.entries).Count; rejected = @($catalog.rejected) }
    sqlite       = [ordered]@{ accessor = $sqliteAccessor }
    scan         = [ordered]@{
        inventory  = @($scan.inventory)
        candidates = @($scan.candidates)
        skipped    = @($scan.skipped)
        unknown    = @($scan.unknown)
        orphans    = @($scan.orphans)
        probe      = $scan.probe
        totals     = $scan.totals
    }
}
$result[$action] = $runSection

$artifacts = Write-HostCleanArtifacts -DataDir $dataDir -Result $result -Config $values -Now $Now
$resultPath = $artifacts.result_path

if (-not $Quiet) {
    $summary = [ordered]@{
        host         = $env:COMPUTERNAME
        platform     = $Platform
        supported    = $supported
        reason       = $reason
        action       = $action
        profile      = $values.Profile
        elevated     = $elevated
        catalog      = $catalog.path
        entries      = @($catalog.entries).Count
        rejected     = @($catalog.rejected).Count
        candidates   = @($scan.candidates).Count
        skipped      = @($scan.skipped).Count
        unknown      = @($scan.unknown).Count
        probe_orphans = $scan.totals.probe_orphans
        deleted      = $(if ($action -eq 'clean') { $runSection.totals.deleted } else { 0 })
        migrated     = $(if ($action -eq 'migrate') { $runSection.totals.migrated } else { 0 })
        reclaimed    = $(if ($action -eq 'clean') { $runSection.totals.reclaimed_bytes } else { 0 })
        result_path  = $resultPath
        markdown     = $artifacts.markdown_path
        ledger       = $artifacts.ledger_path
        suggestions  = $artifacts.suggestions_path
    }
    Write-Output (ConvertTo-HostCleanJson -InputObject $summary)
}

exit 0
