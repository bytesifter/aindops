# ================================================================
# @component: and-localenv-govern/tests/config
# @desc:      参数解析链（本次输入 > 声明面 > 兜底）、profile 默认、
#              report-only 只读、未知参数报错、声明缺失 / 越界降级、
#              未知机制条目拒收并记账。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $here 'lib/entry.ps1')
. (Join-Path $skillRoot 'scripts/lib/catalog.ps1')
. (Join-Path $skillRoot 'scripts/lib/config.ps1')
. (Join-Path $skillRoot 'scripts/lib/clean.ps1')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$tmp = New-TestRoot 'config'
$missingDecl = Join-Path $tmp 'not-exists.yaml'

Write-Host 'G1 解析链三段'

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $missingDecl
Assert-Equal 'apply' $cfg.values.Profile 'G1.1 profile 兜底为 apply'
Assert-Equal 'default' $cfg.sources.Profile 'G1.2 兜底来源标记为 default'
Assert-Equal 14 $cfg.values.AgeDays 'G1.3 age_days 兜底为 14'

$decl = Join-Path $tmp 'andops.yaml'
$declText = @(
    '# 项目声明面',
    'env: "auto"',
    'skills:',
    '  and-localenv-govern:',
    '    age_days: 45',
    '    profile: report-only',
    '    deny_list:',
    '      - "%TEMP%\keep-me"',
    '      - "C:\secret"',
    ''
) -join "`n"
[IO.File]::WriteAllText($decl, $declText, $utf8NoBom)

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $decl
Assert-Equal 45 $cfg.values.AgeDays 'G1.4 声明面覆盖兜底'
Assert-Equal 'declaration' $cfg.sources.AgeDays 'G1.5 声明来源标记为 declaration'
Assert-Equal 'report-only' $cfg.values.Profile 'G1.6 声明面覆盖 profile'
Assert-Equal 2 @($cfg.values.DenyList).Count 'G1.7 声明面列表被解析为两项'

$cfg = Resolve-HostCleanConfig -Explicit @{ AgeDays = 3 } -DeclarationPath $decl
Assert-Equal 3 $cfg.values.AgeDays 'G1.8 本次输入覆盖声明面'
Assert-Equal 'input' $cfg.sources.AgeDays 'G1.9 输入来源标记为 input'

Write-Host 'G2 声明缺失与越界降级'

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $missingDecl
Assert-True (@($cfg.warnings | Where-Object { $_ -match '未声明' }).Count -ge 1) 'G2.1 声明缺失提示未声明'

$flowDecl = Join-Path $tmp 'flow.yaml'
[IO.File]::WriteAllText($flowDecl, "skills: { and-localenv-govern: { age_days: 45 } }`n", $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $flowDecl
Assert-True (@($cfg.warnings | Where-Object { $_ -match '未声明' }).Count -ge 1) 'G2.2 越界结构降级为未声明'
Assert-Equal 14 $cfg.values.AgeDays 'G2.3 越界结构回落兜底'

# 退役键按片段拼装：既断言「旧键不解析且点名提示」，又不在活跃面留旧名字面量。
$retiredDecl = Join-Path $tmp 'retired-key.yaml'
$retiredKey = '  ' + 'and-' + 'host-govern' + ':'
[IO.File]::WriteAllText($retiredDecl, @(
        'skills:',
        $retiredKey,
        '    age_days: 45',
        ''
    ) -join "`n", $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $retiredDecl
Assert-True (@($cfg.warnings | Where-Object { $_ -match '退役' }).Count -ge 1) 'G2.4 已退役声明键报显式 warning'
Assert-Equal 14 $cfg.values.AgeDays 'G2.5 退役键不被解析（回落兜底，不静默生效）'

Write-Host 'G3 入口端到端（report-only）'

$fixture = New-TestRoot 'config-entry'
$oldDir = Join-Path $fixture 'cache-old'
$newDir = Join-Path $fixture 'cache-new'
[void](New-TestFile (Join-Path $oldDir 'payload.bin') ('o' * 2048) (Get-Date).AddDays(-60))
[void](New-TestFile (Join-Path $newDir 'payload.bin') ('n' * 2048) (Get-Date).AddHours(-1))

$catalog = Join-Path $fixture 'fixture.tsv'
$catalogRows = @(
    "user`t$oldDir`tage-sweep`t-`tmedium`tuser`tno`t旧缓存样本"
    "user`t$newDir`tage-sweep`t-`tmedium`tuser`tno`t新缓存样本"
    "user`t$newDir`trm-rf`t-`tmedium`tuser`tno`t非法机制样本"
) -join "`n"
[IO.File]::WriteAllText($catalog, $catalogRows + "`n", $utf8NoBom)

$emptyRoot = Join-Path $fixture 'scan-root'
[void](New-Item -ItemType Directory -Path $emptyRoot -Force)
$dataRoot = Join-Path $fixture 'data'

$entry = Join-Path $skillRoot 'scripts/host-govern.ps1'
$entryArgs = @(
    '-Profile', 'report-only',
    '-CatalogPath', $catalog,
    '-DataRoot', $dataRoot,
    '-UnknownRoots', $emptyRoot,
    '-Now', '2026-10-31T12:00:00'
)
$run = Invoke-HostGovernEntry -ScriptPath $entry -Arguments $entryArgs
Assert-Equal 0 $run.code ('G3.1 入口 report-only 退出码 0（实际 ' + $run.code + '，耗时 ' + $run.duration_ms + ' ms）')
Assert-True (Test-Path -LiteralPath $oldDir) 'G3.2 report-only 不删除任何目标'

$resultPath = Join-Path (Join-Path $dataRoot $env:COMPUTERNAME) 'result.json'
Assert-FileExists $resultPath 'G3.3 结果 JSON 落盘'
if (Test-Path -LiteralPath $resultPath) {
    $result = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $rejected = @($result.catalog.rejected | Where-Object { $null -ne $_ })
    Assert-Equal 1 $rejected.Count 'G3.4 未知机制条目被拒收记账'
    Assert-Match ([string]$rejected[0].reason) '机制' 'G3.5 拒收原因指向机制'
}

Write-Host 'G4 未知参数报错'

$badRun = Invoke-HostGovernEntry -ScriptPath $entry -Arguments @('-NotAParameter', '1')
Assert-True ($badRun.code -ne 0) ('G4.1 未知参数导致非零退出（实际 ' + $badRun.code + '）')
Assert-Match ([string]$badRun.output) 'NotAParameter|参数|parameter' 'G4.2 报错点名未知参数'

Write-Host 'G5 动作轴'

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $missingDecl
Assert-Equal 'clean' $cfg.values.Action 'G5.1 action 默认 clean'
Assert-Equal 'default' $cfg.sources.Action 'G5.2 action 兜底来源标记为 default'

$cfg = Resolve-HostCleanConfig -Explicit @{ Action = 'migrate' } -DeclarationPath $missingDecl
Assert-Equal 'migrate' $cfg.values.Action 'G5.3 显式 migrate 生效'
Assert-Equal 'input' $cfg.sources.Action 'G5.4 来源标记为 input'

$actionDecl = Join-Path $tmp 'action.yaml'
[IO.File]::WriteAllText($actionDecl, @(
        'skills:',
        '  and-localenv-govern:',
        '    action: migrate',
        ''
    ) -join "`n", $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $actionDecl
Assert-Equal 'migrate' $cfg.values.Action 'G5.5 声明面 action 生效'
Assert-Equal 'declaration' $cfg.sources.Action 'G5.6 来源标记为 declaration'

$unknownThrew = $false
try { [void](Resolve-HostCleanConfig -Explicit @{ Action = 'rename' } -DeclarationPath $missingDecl) } catch { $unknownThrew = $true }
Assert-True $unknownThrew 'G5.7 未知动作报错'

$allThrew = $false
try { [void](Resolve-HostCleanConfig -Explicit @{ Action = 'all' } -DeclarationPath $missingDecl) } catch { $allThrew = $true }
Assert-True $allThrew 'G5.8 all 不被接受'

Write-Host 'G6 机制族按表分派与跨族拒收'

Assert-Equal 6 @(Get-HostCleanMechanisms -Kind 'clean').Count 'G6.1 清理族六机制'
Assert-True ((Get-HostCleanMechanisms -Kind 'clean') -contains 'file-sweep') 'G6.1b 清理族含文件粒度机制'
Assert-True ((Get-HostCleanMechanisms -Kind 'clean') -contains 'app-reclaim') 'G6.1c 清理族含应用回收机制'
Assert-Equal 3 @(Get-HostCleanMechanisms -Kind 'migrate').Count 'G6.2 迁移族三机制'
Assert-True ((Get-HostCleanMechanisms -Kind 'clean') -notcontains 'move-link') 'G6.3 清理族不含迁移机制'

$crossRoot = New-TestRoot 'cross-family'
$cleanCross = Join-Path $crossRoot 'clean.tsv'
[IO.File]::WriteAllText($cleanCross, @(
        "domain`ttarget`tmechanism`tparam`trisk`tscope`televated`tnote",
        "user`t%TEMP%\sample`tmove-link`t-`tmedium`tuser`tno`t跨族样本",
        ''
    ) -join "`n", $utf8NoBom)
$read = Read-HostCleanCatalog -Path $cleanCross -Kind 'clean'
Assert-Equal 0 (@($read.entries).Count) 'G6.4 清理表内的迁移机制被拒收'
Assert-Equal 1 (@($read.rejected).Count) 'G6.5 跨族拒收被记账'
Assert-Match ([string](@($read.rejected)[0]).reason) '机制' 'G6.6 拒收原因指向机制'

$migrateCross = Join-Path $crossRoot 'migrate.tsv'
[IO.File]::WriteAllText($migrateCross, @(
        "domain`tsource`tmechanism`tparam`tdestination`tverify`trollback`trisk`tscope`televated`tnote",
        "user`t%TEMP%\sample`tage-sweep`t-`tD:\x`tbytes`tmove-back`tmedium`tuser`tno`t跨族样本",
        ''
    ) -join "`n", $utf8NoBom)
$read = Read-HostCleanCatalog -Path $migrateCross -Kind 'migrate'
Assert-Equal 0 (@($read.entries).Count) 'G6.7 迁移表内的清理机制被拒收'
Assert-Equal 1 (@($read.rejected).Count) 'G6.8 迁移表跨族拒收被记账'

Write-Host 'G8 文件数上限声明（file_cap）'

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $missingDecl
Assert-Equal 200000 $cfg.values.FileCap 'G8.1 file_cap 兜底为 200000'
Assert-Equal 'default' $cfg.sources.FileCap 'G8.2 file_cap 兜底来源标记为 default'

$capDecl = Join-Path $tmp 'file-cap.yaml'
$capDeclText = @(
    'skills:',
    '  and-localenv-govern:',
    '    file_cap: 123456',
    ''
) -join "`n"
[IO.File]::WriteAllText($capDecl, $capDeclText, $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $capDecl
Assert-Equal 123456 $cfg.values.FileCap 'G8.3 声明面 file_cap 生效'
Assert-Equal 'declaration' $cfg.sources.FileCap 'G8.4 声明来源标记为 declaration'

$cfg = Resolve-HostCleanConfig -Explicit @{ FileCap = 777 } -DeclarationPath $capDecl
Assert-Equal 777 $cfg.values.FileCap 'G8.5 本次输入覆盖声明面'
Assert-Equal 'input' $cfg.sources.FileCap 'G8.6 输入来源标记为 input'

Write-Host 'G9 report-only 对两动作零副作用'

$actionFixture = New-TestRoot 'action-entry'
$actionSource = Join-Path $actionFixture 'cache-source'
$actionPayload = Join-Path $actionSource 'payload.bin'
[void](New-TestFile $actionPayload ('p' * 4096) (Get-Date).AddDays(-60))
$cleanCatalog = Join-Path $actionFixture 'clean.tsv'
[IO.File]::WriteAllText($cleanCatalog, @(
        "domain`ttarget`tmechanism`tparam`trisk`tscope`televated`tnote",
        ("user`t" + $actionSource + "`tage-sweep`t-`tmedium`tuser`tno`t动作样本"),
        ''
    ) -join "`n", $utf8NoBom)
$migrateCatalog = Join-Path $actionFixture 'migrate.tsv'
$migrateDest = Join-Path $actionFixture 'cache-dest'
[IO.File]::WriteAllText($migrateCatalog, @(
        "domain`tsource`tmechanism`tparam`tdestination`tverify`trollback`trisk`tscope`televated`tnote",
        ("user`t" + $actionSource + "`tconfig-redirect`tsample.key`t" + $migrateDest + "`tbytes+config`trestore-config`tmedium`tuser`tno`t动作样本"),
        ''
    ) -join "`n", $utf8NoBom)

$cleanRun = Invoke-HostGovernEntry -ScriptPath $entry -Arguments @(
    '-Action', 'clean', '-Profile', 'report-only', '-CatalogPath', $cleanCatalog,
    '-DataRoot', (Join-Path $actionFixture 'data-clean'), '-Now', '2026-10-31T12:00:00'
)
Assert-Equal 0 $cleanRun.code ('G7.1 clean report-only 退出码 0（实际 ' + $cleanRun.code + '）')
Assert-True (Test-Path -LiteralPath $actionPayload) 'G7.2 clean report-only 零删除'

$migrateRun = Invoke-HostGovernEntry -ScriptPath $entry -Arguments @(
    '-Action', 'migrate', '-Profile', 'report-only', '-CatalogPath', $migrateCatalog,
    '-DataRoot', (Join-Path $actionFixture 'data-migrate'), '-Now', '2026-10-31T12:00:00'
)
Assert-Equal 0 $migrateRun.code ('G7.3 migrate report-only 退出码 0（实际 ' + $migrateRun.code + '）')
Assert-True (Test-Path -LiteralPath $actionPayload) 'G7.4 migrate report-only 零搬移'
Assert-False (Test-Path -LiteralPath $migrateDest) 'G7.5 migrate report-only 不创建目标'

$migrateResultPath = Join-Path (Join-Path (Join-Path $actionFixture 'data-migrate') $env:COMPUTERNAME) 'result.json'
Assert-FileExists $migrateResultPath 'G7.6 迁移结果 JSON 落盘'
if (Test-Path -LiteralPath $migrateResultPath) {
    $migrateResult = Get-Content -LiteralPath $migrateResultPath -Raw -Encoding UTF8 | ConvertFrom-Json
    Assert-Equal 'migrate' ([string]$migrateResult.action) 'G7.7 结果 action 为 migrate'
}

Write-Host 'G10 阈值声明（age_days / subtree_seconds）'

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $missingDecl
Assert-Equal 60 $cfg.values.SubtreeSeconds 'G10.1 subtree_seconds 兜底为 60'
Assert-Equal 'default' $cfg.sources.SubtreeSeconds 'G10.2 subtree_seconds 兜底来源标记为 default'

$tuneDecl = Join-Path $tmp 'threshold.yaml'
[IO.File]::WriteAllText($tuneDecl, @(
        'skills:',
        '  and-localenv-govern:',
        '    age_days: 7',
        '    subtree_seconds: 360',
        ''
    ) -join "`n", $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $tuneDecl
Assert-Equal 7 $cfg.values.AgeDays 'G10.3 声明 age_days 为 7 时有效年龄门为 7'
Assert-Equal 'declaration' $cfg.sources.AgeDays 'G10.4 age_days 来源标记为 declaration'
Assert-Equal 360 $cfg.values.SubtreeSeconds 'G10.5 声明 subtree_seconds 为 360 时生效'
Assert-Equal 'declaration' $cfg.sources.SubtreeSeconds 'G10.6 subtree_seconds 来源标记为 declaration'

$secFixture = Join-Path $tmp 'sweep-seconds'
[void](New-TestFile (Join-Path $secFixture 'stale.bin') ('s' * 10) (Get-Date).AddDays(-60))
$resSec = Invoke-HostCleanClean -Candidates @([pscustomobject]@{
        domain = 'user'; target = $secFixture; mechanism = 'file-sweep'; param = '-'
        risk = 'medium'; elevated = 'no'; age_days = 7; bytes = 10; entries = 1
        max_last_write = $null; truncated = $false; excluded_paths = @()
    }) -Boundary @($secFixture) `
    -Config @{ AgeDays = 7; DenyList = @(); SubtreeCap = 1000; FileCap = 1000; SubtreeSeconds = 360 } `
    -Now (Get-Date) -Profile 'apply' -Elevated $false
$actSec = @($resSec.actions)[0]
Assert-Equal 'deleted' $actSec.status 'G10.7 声明预算被 file-sweep 接收（360 秒内完成）'
Assert-Equal 1 $actSec.files_deleted 'G10.8 file-sweep 按声明预算删除过门文件'

$diagCand = [pscustomobject]@{ param = '30'; target = '%LOCALAPPDATA%\CrashDumps' }
Assert-Equal 30 (Get-HostCleanEffectiveAge -Candidate $diagCand -Fallback 7) 'G10.9 条目 param 为 30 时不受全局 7 影响'
$dashCand = [pscustomobject]@{ param = '-'; target = '%TEMP%' }
Assert-Equal 7 (Get-HostCleanEffectiveAge -Candidate $dashCand -Fallback 7) 'G10.10 条目 param 为 - 时取全局 7'

Write-Host 'G11 探针参数（probe_roots / probe_depth / probe_budget_seconds）'

$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $missingDecl
Assert-True (@($cfg.values.ProbeRoots) -is [array]) 'G11.1 probe_roots 兜底为数组'
Assert-Equal 4 @($cfg.values.ProbeRoots).Count 'G11.2 probe_roots 兜底为四容器'
Assert-Match ([string](@($cfg.values.ProbeRoots)[0])) '%USERPROFILE%' 'G11.3 probe_roots 兜底含 USERPROFILE 容器'
Assert-Equal 1 $cfg.values.ProbeDepth 'G11.4 probe_depth 兜底为 1（正整数）'
Assert-Equal 20 $cfg.values.ProbeBudgetSeconds 'G11.5 probe_budget_seconds 兜底为 20（正整数）'
Assert-Equal 'default' $cfg.sources.ProbeDepth 'G11.6 probe_depth 兜底来源标记为 default'

$probeDecl = Join-Path $tmp 'probe.yaml'
[IO.File]::WriteAllText($probeDecl, @(
        'skills:',
        '  and-localenv-govern:',
        '    probe_depth: 2',
        '    probe_budget_seconds: 45',
        '    probe_roots:',
        '      - "%USERPROFILE%"',
        '      - "%LOCALAPPDATA%"',
        ''
    ) -join "`n", $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $probeDecl
Assert-Equal 2 $cfg.values.ProbeDepth 'G11.7 声明面 probe_depth 生效'
Assert-Equal 'declaration' $cfg.sources.ProbeDepth 'G11.8 probe_depth 来源标记为 declaration'
Assert-Equal 45 $cfg.values.ProbeBudgetSeconds 'G11.9 声明面 probe_budget_seconds 生效'
Assert-Equal 2 @($cfg.values.ProbeRoots).Count 'G11.10 声明面 probe_roots 覆盖为两项'

$badProbeDecl = Join-Path $tmp 'probe-bad.yaml'
[IO.File]::WriteAllText($badProbeDecl, @(
        'skills:',
        '  and-localenv-govern:',
        '    probe_depth: 0',
        '    probe_budget_seconds: -5',
        ''
    ) -join "`n", $utf8NoBom)
$cfg = Resolve-HostCleanConfig -Explicit @{} -DeclarationPath $badProbeDecl
Assert-Equal 1 $cfg.values.ProbeDepth 'G11.11 probe_depth 非法值回退兜底'
Assert-Equal 20 $cfg.values.ProbeBudgetSeconds 'G11.12 probe_budget_seconds 非法值回退兜底'
Assert-True (@($cfg.warnings | Where-Object { $_ -match 'ProbeDepth' }).Count -ge 1) 'G11.13 probe_depth 非法值写入 warning'
Assert-True (@($cfg.warnings | Where-Object { $_ -match 'ProbeBudgetSeconds' }).Count -ge 1) 'G11.14 probe_budget_seconds 非法值写入 warning'

$cfg = Resolve-HostCleanConfig -Explicit @{ ProbeDepth = 2 } -DeclarationPath $missingDecl
Assert-Equal 2 $cfg.values.ProbeDepth 'G11.15 本次输入覆盖 probe_depth'
Assert-Equal 'input' $cfg.sources.ProbeDepth 'G11.16 probe_depth 来源标记为 input'


Complete-Tests -Suite 'config'
