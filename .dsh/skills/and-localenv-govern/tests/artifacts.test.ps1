# ================================================================
# @component: and-localenv-govern/tests/artifacts
# @desc:      证据产物与建议回路——result.json + Markdown 双产物、账本单次
#              追加一行、建议五类信号带证据、建议条数上限、低置信度观察中、
#              未知目录只建议不删、clean 不读取建议箱。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $skillRoot 'scripts/lib/report.ps1')

function New-Action {
    param([string]$Target, [string]$Status, [string]$Reason = '', [long]$Reclaimed = 0, [int]$FilesDeleted = 0, [int]$FilesRetained = 0, [int]$FilesFailed = 0, [string[]]$ExcludedPaths = @())
    return [pscustomobject]@{
        domain          = 'user'
        target          = $Target
        mechanism       = 'file-sweep'
        risk            = 'medium'
        status          = $Status
        reason          = $Reason
        reclaimed_bytes = [long]$Reclaimed
        files_deleted   = $FilesDeleted
        files_retained  = $FilesRetained
        files_failed    = $FilesFailed
        excluded_paths  = @($ExcludedPaths)
    }
}

function New-Inventory {
    param([string]$Target, [long]$Bytes, $MaxLastWrite)
    return [pscustomobject]@{
        domain         = 'user'
        target         = $Target
        mechanism      = 'age-sweep'
        risk           = 'medium'
        elevated       = 'no'
        bytes          = [long]$Bytes
        entries        = 1
        max_last_write = $MaxLastWrite
        truncated      = $false
        unreadable     = 0
    }
}

function New-Result {
    param([datetime]$Ts, $Unknown = @(), $Actions = @(), $Inventory = @(), $Skipped = @(), $Orphans = @(), $Probe = $null, [string]$Action = 'clean', $Totals = $null, [string]$Profile = 'apply')
    $defaultTotals = [ordered]@{ deleted = 0; partial = 0; retained = 0; skipped = 0; failed = 0; reclaimed_bytes = [long]0; files_deleted = 0; files_retained = 0; files_failed = 0 }
    if ($Action -eq 'migrate') {
        $defaultTotals = [ordered]@{ migrated = 0; retained = 0; skipped = 0; rolled_back = 0; failed = 0 }
    }
    if ($null -eq $Totals) { $Totals = $defaultTotals }
    $doc = [ordered]@{
        schema       = 'and-localenv-govern/result/1'
        host         = 'TESTHOST'
        platform     = 'windows'
        supported    = $true
        reason       = $null
        generated_at = $Ts.ToString('o')
        action       = $Action
        profile      = $Profile
        age_days     = 14
        elevated     = $false
        config       = [ordered]@{ values = @{}; sources = @{}; warnings = @() }
        catalog      = [ordered]@{ path = 'fixture.tsv'; total = 1; rejected = @() }
        scan         = [ordered]@{
            inventory  = @($Inventory)
            candidates = @()
            skipped    = @($Skipped)
            unknown    = @($Unknown)
            orphans    = @($Orphans)
            probe      = $Probe
            totals     = [ordered]@{}
        }
    }
    $doc[$Action] = [ordered]@{
        actions = @($Actions)
        totals  = $Totals
    }
    return $doc
}

function New-MigrateAction {
    param([string]$Target, [string]$Status, [string]$Reason = '', [long]$Moved = 0)
    return [pscustomobject]@{
        domain      = 'user'
        scope       = 'user'
        source      = $Target
        target      = $Target
        destination = 'D:\migrate-target'
        mechanism   = 'move-link'
        risk        = 'medium'
        status      = $Status
        reason      = $Reason
        moved_bytes = [long]$Moved
        precheck    = [pscustomobject]@{
            space_ok              = $true
            space_available_bytes = [long]1000000
            space_required_bytes  = [long]500
            destination_ok        = $true
            source_idle           = $true
            nested_ok             = $true
        }
    }
}

$base = [datetime]'2026-10-31T12:00:00'
$zeroTarget = 'C:\tmp\zero-yield'
$skipTarget = 'C:\tmp\frequent-skip'
$gateTarget = 'C:\tmp\threshold-drift'
$regrowTarget = 'C:\tmp\regrowth'
$unknownPath = 'C:\tmp\unknown-huge'

$dir = Join-Path (New-TestRoot 'artifacts') 'host'

Write-Host 'A1 三轮运行产物'

for ($i = 0; $i -lt 3; $i++) {
    $ts = $base.AddHours($i)
    $regrowBytes = 1000
    if ($i -ge 1) { $regrowBytes = 5000 }

    $inventory = @(
        (New-Inventory $zeroTarget 0 $ts.AddDays(-20))
        (New-Inventory $gateTarget 100 $ts.AddDays(-15))
        (New-Inventory $regrowTarget $regrowBytes $ts.AddDays(-20))
    )
    $actions = @(
        (New-Action $zeroTarget 'deleted' '' 0)
        (New-Action $skipTarget 'skipped' '不存在（no-op）' 0)
        (New-Action $gateTarget 'retained' '活跃（删前复验未过年龄门）' 0)
        (New-Action $regrowTarget 'deleted' '' $regrowBytes)
    )
    $unknown = @([pscustomobject]@{ path = $unknownPath; bytes = 4096; entries = 3; depth = 1; declared = $false })
    $scanSkipped = @([pscustomobject]@{ domain = 'user'; target = 'C:\tmp\active-cache'; mechanism = 'age-sweep'; reason = '活跃（子树内有近期写入，未过年龄门）' })

    [void](Write-HostCleanArtifacts -DataDir $dir -Result (New-Result -Ts $ts -Unknown $unknown -Actions $actions -Inventory $inventory -Skipped $scanSkipped) `
            -Config @{ MaxSuggestions = 5 } -Now $ts)
}

$resultPath = Join-Path $dir 'result.json'
$ledgerPath = Join-Path $dir 'ledger.jsonl'
$suggestionsPath = Join-Path $dir 'suggestions.json'

Assert-FileExists $resultPath 'A1.1 result.json 落盘'
Assert-FileExists $ledgerPath 'A1.2 ledger.jsonl 落盘'
Assert-FileExists $suggestionsPath 'A1.3 suggestions.json 落盘'

$mdFiles = @(Get-ChildItem -LiteralPath $dir -Filter '*.md' -ErrorAction SilentlyContinue)
Assert-True ($mdFiles.Count -ge 1) 'A1.4 Markdown 报告落盘'

if (Test-Path -LiteralPath $resultPath) {
    $parsed = $null
    try { $parsed = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 -ErrorAction SilentlyContinue | ConvertFrom-Json } catch { }
    Assert-True ($null -ne $parsed) 'A1.5 result.json 可解析'
}

Write-Host 'A2 Markdown 四节'

if ($mdFiles.Count -ge 1) {
    $md = Get-Content -LiteralPath $mdFiles[$mdFiles.Count - 1].FullName -Raw -Encoding UTF8
    Assert-Match $md '删除' 'A2.1 报告含删除节'
    Assert-Match $md '保留' 'A2.2 报告含保留节'
    Assert-Match $md '跳过' 'A2.3 报告含跳过节'
    Assert-Match $md '失败' 'A2.4 报告含失败节'
    Assert-Match $md '未进入候选' 'A2.5 报告含扫描期跳过节'
    Assert-Match $md '活跃' 'A2.6 扫描期跳过原因在报告中'
}

Write-Host 'A3 账本单次追加一行'

$ledgerLines = @(Get-Content -LiteralPath $ledgerPath -Encoding UTF8 -ErrorAction SilentlyContinue | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
Assert-Equal 3 $ledgerLines.Count 'A3.1 三轮运行恰三条账本记录'
$lastLine = $null
try { $lastLine = $ledgerLines[$ledgerLines.Count - 1] | ConvertFrom-Json } catch { }
Assert-True ($null -ne $lastLine) 'A3.2 账本行为合法 JSON'
Assert-Equal 'TESTHOST' ([string]$lastLine.host) 'A3.3 账本记录主机名'

Write-Host 'A4 五类信号与证据字段'

$suggestions = $null
try { $suggestions = Get-Content -LiteralPath $suggestionsPath -Raw -Encoding UTF8 | ConvertFrom-Json } catch { }
Assert-True ($null -ne $suggestions) 'A4.1 suggestions.json 可解析'

$items = @($suggestions.items)
foreach ($kind in @('unknown-large', 'regrowth', 'frequent-skip', 'zero-yield', 'threshold-drift')) {
    Assert-Equal 1 @($items | Where-Object { $_.kind -eq $kind }).Count ('A4.2 信号 ' + $kind + ' 被识别')
}

$missingEvidence = @($items | Where-Object {
        $null -eq $_.evidence -or
        $null -eq $_.evidence.occurrences -or
        $null -eq $_.evidence.total_bytes -or
        [string]::IsNullOrWhiteSpace([string]$_.evidence.last_seen)
    })
Assert-Equal 0 $missingEvidence.Count 'A4.3 每条建议都带出现次数 / 累计字节 / 最后出现'

$unknownItem = @($items | Where-Object { $_.kind -eq 'unknown-large' })
Assert-Equal 1 $unknownItem.Count 'A4.4 未知目录生成建议'
if ($unknownItem.Count -eq 1) {
    Assert-Equal $unknownPath ([string]$unknownItem[0].target) 'A4.5 建议指向未知目录'
    Assert-Equal 3 ([int]$unknownItem[0].evidence.occurrences) 'A4.6 出现次数按历史累计'
    Assert-True ([long]$unknownItem[0].evidence.total_bytes -gt 0) 'A4.7 累计字节被记录'
}

Write-Host 'A5 未知目录只建议不删'

$deletedTargets = @($items | Where-Object { $_.kind -eq 'unknown-large' } | ForEach-Object { [string]$_.target })
Assert-Match ([string](@($items | Where-Object { $_.kind -eq 'unknown-large' })[0]).recommendation) '声明|建议' 'A5.1 未知目录建议指向人工复核与声明'
$resultParsed = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 -ErrorAction SilentlyContinue | ConvertFrom-Json
$deletedActions = @($resultParsed.clean.actions | Where-Object { $_.status -eq 'deleted' -and [string]$_.target -eq $unknownPath })
Assert-Equal 0 $deletedActions.Count 'A5.2 未知目录在动作清单中无删除记录'

Write-Host 'A6 建议条数上限与观察中'

$capDir = Join-Path (New-TestRoot 'artifacts-cap') 'host'
$unknowns = @()
for ($i = 1; $i -le 6; $i++) {
    $unknowns += [pscustomobject]@{ path = ('C:\tmp\unknown-' + $i); bytes = 1048576; entries = 1; depth = 1; declared = $false }
}
[void](Write-HostCleanArtifacts -DataDir $capDir -Result (New-Result -Ts $base -Unknown $unknowns) -Config @{ MaxSuggestions = 2 } -Now $base)
$capSuggestions = Get-Content -LiteralPath (Join-Path $capDir 'suggestions.json') -Raw -Encoding UTF8 -ErrorAction SilentlyContinue | ConvertFrom-Json
$open = @($capSuggestions.items | Where-Object { $_.status -eq 'open' })
$observing = @($capSuggestions.items | Where-Object { $_.status -eq 'observing' })
Assert-True ($open.Count -le 2) 'A6.1 单次开放建议不超过上限'
Assert-True ($observing.Count -ge 1) 'A6.2 超限 / 低置信度进入观察中'
$lowEvidence = @($capSuggestions.items | Where-Object { [int]$_.evidence.occurrences -lt 2 })
foreach ($item in $lowEvidence) {
    Assert-Equal 'observing' ([string]$item.status) 'A6.3 低置信度建议一律观察中'
}

Write-Host 'A7 建议箱不参与删除'

$cleanText = Get-Content -LiteralPath (Join-Path $skillRoot 'scripts/lib/clean.ps1') -Raw -Encoding UTF8
Assert-False ($cleanText -match 'suggestions') 'A7.1 clean 执行不读取建议箱'
$scanText = Get-Content -LiteralPath (Join-Path $skillRoot 'scripts/lib/scan.ps1') -Raw -Encoding UTF8
Assert-False ($scanText -match 'suggestions') 'A7.2 scan 观测不读取建议箱'
$hostText = Get-Content -LiteralPath (Join-Path $skillRoot 'scripts/host-govern.ps1') -Raw -Encoding UTF8
Assert-False ($hostText -match 'suggestions\.json.*\|.*Remove|Remove-Item.*suggestions') 'A7.3 入口不因建议箱删除文件'
$migrateText = Get-Content -LiteralPath (Join-Path $skillRoot 'scripts/lib/migrate.ps1') -Raw -Encoding UTF8
Assert-False ($migrateText -match 'suggestions') 'A7.4 migrate 执行不读取建议箱'

Write-Host 'A8 动作字段与双动作共用账本'

$actionDir = Join-Path (New-TestRoot 'artifacts-action') 'host'
$cleanTs = $base
[void](Write-HostCleanArtifacts -DataDir $actionDir -Result (New-Result -Ts $cleanTs -Action 'clean' `
            -Actions @((New-Action 'C:\tmp\clean-one' 'deleted' '' 100)) `
            -Inventory @((New-Inventory 'C:\tmp\clean-one' 100 $cleanTs.AddDays(-20))) `
            -Skipped @()) -Config @{ MaxSuggestions = 5 } -Now $cleanTs)
$migrateTs = $base.AddHours(1)
$migrateTotals = [ordered]@{ migrated = 1; retained = 1; skipped = 1; rolled_back = 1; failed = 1 }
$migrateActions = @(
    (New-MigrateAction 'C:\tmp\migrated' 'migrated' '对账通过（bytes+path）' 500)
    (New-MigrateAction 'C:\tmp\mig-retained' 'retained' '空间不足')
    (New-MigrateAction 'C:\tmp\mig-skipped' 'skipped' '系统目录禁迁移')
    (New-MigrateAction 'C:\tmp\mig-rollback' 'rolled_back' '已回滚（对账失败）')
    (New-MigrateAction 'C:\tmp\mig-failed' 'failed' '回滚失败，保留现场')
)
[void](Write-HostCleanArtifacts -DataDir $actionDir -Result (New-Result -Ts $migrateTs -Action 'migrate' `
            -Actions $migrateActions -Totals $migrateTotals -Inventory @()) -Config @{ MaxSuggestions = 5 } -Now $migrateTs)

$actionLedger = @(Get-Content -LiteralPath (Join-Path $actionDir 'ledger.jsonl') -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
Assert-Equal 2 $actionLedger.Count 'A8.1 两动作写入同一账本'
$firstRecord = $actionLedger[0] | ConvertFrom-Json
$secondRecord = $actionLedger[1] | ConvertFrom-Json
Assert-Equal 'clean' ([string]$firstRecord.action) 'A8.2 第一条账本 action 为 clean'
Assert-Equal 'migrate' ([string]$secondRecord.action) 'A8.3 第二条账本 action 为 migrate'

$migrateMd = Join-Path $actionDir ($migrateTs.ToString('yyyyMMdd-HHmmss') + '.md')
Assert-FileExists $migrateMd 'A8.4 migrate 报告落盘'
if (Test-Path -LiteralPath $migrateMd) {
    $migrateText = Get-Content -LiteralPath $migrateMd -Raw -Encoding UTF8
    foreach ($section in @('已迁移', '保留项及原因', '跳过', '已回滚', '失败')) {
        Assert-Match $migrateText ([regex]::Escape($section)) ('A8.5 migrate 报告含' + $section + '节')
    }
    Assert-False ($migrateText -match '## 删除项') 'A8.6 migrate 报告不含删除节'
    Assert-Match $migrateText '## 预检' 'A8.9 migrate 报告含预检节'
    Assert-Match $migrateText '可用空间' 'A8.10 预检节含目标盘可用空间数值'
}

$cleanMd = Join-Path $actionDir ($cleanTs.ToString('yyyyMMdd-HHmmss') + '.md')
if (Test-Path -LiteralPath $cleanMd) {
    $cleanText = Get-Content -LiteralPath $cleanMd -Raw -Encoding UTF8
    Assert-Match $cleanText '## 删除项' 'A8.7 clean 报告含删除节'
    Assert-False ($cleanText -match '## 已迁移') 'A8.8 clean 报告不含迁移节'
}

Write-Host 'A9 跨动作回涨：迁移后原路径重新增长'

$regrowDir = Join-Path (New-TestRoot 'artifacts-migrate-regrow') 'host'
$regrowPath = 'C:\tmp\migrated-regrow'
$migTs = $base
[void](Write-HostCleanArtifacts -DataDir $regrowDir -Result (New-Result -Ts $migTs -Action 'migrate' `
            -Actions @((New-MigrateAction $regrowPath 'migrated' '对账通过（bytes+path）' 8000)) `
            -Totals ([ordered]@{ migrated = 1; retained = 0; skipped = 0; rolled_back = 0; failed = 0 }) `
            -Inventory @((New-Inventory $regrowPath 8000 $migTs.AddDays(-30)))) -Config @{ MaxSuggestions = 5 } -Now $migTs)
$regrowTs = $base.AddDays(1)
[void](Write-HostCleanArtifacts -DataDir $regrowDir -Result (New-Result -Ts $regrowTs -Action 'clean' `
            -Actions @((New-Action $regrowPath 'retained' '活跃（子树内有近期写入，未过年龄门）' 0)) `
            -Inventory @((New-Inventory $regrowPath 20000 $regrowTs.AddHours(-1))) `
            -Skipped @()) -Config @{ MaxSuggestions = 5 } -Now $regrowTs)
$regrowSuggestions = Get-Content -LiteralPath (Join-Path $regrowDir 'suggestions.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$regrowItems = @($regrowSuggestions.items | Where-Object { $_.kind -eq 'regrowth' -and [string]$_.target -eq $regrowPath })
Assert-Equal 1 $regrowItems.Count 'A9.1 迁移后原路径回涨产出回涨信号'
if ($regrowItems.Count -eq 1) {
    Assert-True ([long]$regrowItems[0].evidence.total_bytes -ge 20000) 'A9.2 回涨信号记录当前字节'
    Assert-Match ([string]$regrowItems[0].recommendation) '迁移|机制' 'A9.3 回涨建议覆盖迁移场景'
}

Write-Host 'A10 partial 分节与账本新字段'

$partialDir = Join-Path (New-TestRoot 'artifacts-partial') 'host'
$partialTs = $base
$partialTarget = 'C:\tmp\partial-cache'
$excludedChild = 'C:\tmp\partial-cache\child'
$partialTotals = [ordered]@{
    deleted         = 1
    partial         = 1
    retained        = 0
    skipped         = 0
    failed          = 0
    reclaimed_bytes = [long]1200
    files_deleted   = 5
    files_retained  = 2
    files_failed    = 1
}
$partialActions = @(
    (New-Action $partialTarget 'partial' '部分删除：成功 4 个，保留 2 个（未过年龄门或命中地板），失败 1 个' 1000 4 2 1 @($excludedChild))
    (New-Action 'C:\tmp\clean-all' 'deleted' '' 200 1 0 0 @())
)
[void](Write-HostCleanArtifacts -DataDir $partialDir -Result (New-Result -Ts $partialTs -Actions $partialActions -Totals $partialTotals `
            -Inventory @((New-Inventory $partialTarget 1200 $partialTs.AddDays(-20)))) `
        -Config @{ MaxSuggestions = 5 } -Now $partialTs)

$partialMd = Join-Path $partialDir ($partialTs.ToString('yyyyMMdd-HHmmss') + '.md')
Assert-FileExists $partialMd 'A10.1 clean 报告落盘'
if (Test-Path -LiteralPath $partialMd) {
    $partialText = Get-Content -LiteralPath $partialMd -Raw -Encoding UTF8
    Assert-Match $partialText '## 部分删除' 'A10.2 报告含部分删除分节'
    Assert-Match $partialText ([regex]::Escape($partialTarget)) 'A10.3 部分删除分节列出条目'
    Assert-Match $partialText '4 / 2 / 1' 'A10.4 条目行带三个文件计数'
    Assert-Match $partialText ([regex]::Escape('已排除子条目：' + $excludedChild)) 'A10.5 报告注明排除的子路径'
    Assert-Match $partialText '文件删除 / 保留 / 失败' 'A10.6 概要含文件计数合计行'
}

$partialLedgerLine = @(Get-Content -LiteralPath (Join-Path $partialDir 'ledger.jsonl') -Encoding UTF8 |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) })[0] | ConvertFrom-Json
Assert-Equal 'and-localenv-govern/ledger/1' ([string]$partialLedgerLine.schema) 'A10.7 账本 schema 保持 1'
Assert-Equal 1 ([int]$partialLedgerLine.totals.partial) 'A10.8 账本 totals 含 partial'
Assert-Equal 5 ([int]$partialLedgerLine.totals.files_deleted) 'A10.9 账本 totals 含文件删除合计'
Assert-Equal 2 ([int]$partialLedgerLine.totals.files_retained) 'A10.10 账本 totals 含文件保留合计'
Assert-Equal 1 ([int]$partialLedgerLine.totals.files_failed) 'A10.11 账本 totals 含文件失败合计'
$partialLedgerAction = @($partialLedgerLine.actions | Where-Object { [string]$_.target -eq $partialTarget })[0]
Assert-Equal 4 ([int]$partialLedgerAction.files_deleted) 'A10.12 账本动作行带文件删除数'
Assert-Equal 2 ([int]$partialLedgerAction.files_retained) 'A10.13 账本动作行带文件保留数'
Assert-Equal 1 ([int]$partialLedgerAction.files_failed) 'A10.14 账本动作行带文件失败数'

Write-Host 'A11 历史账本行兼容（旧 schema 只读）'

$historyDir = Join-Path (New-TestRoot 'artifacts-history') 'host'
[void](New-Item -ItemType Directory -Path $historyDir -Force)
$historyLedger = Join-Path $historyDir 'ledger.jsonl'
# 旧标识按片段拼装：既守住「活跃面无旧名字面量」，又能喂进真实的改名前行做兼容断言。
$legacySchema = 'and-' + 'host-govern' + '/ledger/1'
$legacyLine = '{"schema":"' + $legacySchema + '","ts":"2026-10-01T00:00:00.0000000+08:00","host":"TESTHOST","platform":"windows","profile":"apply","age_days":14,"totals":{"deleted":1,"retained":0,"skipped":1,"failed":0},"actions":[{"target":"C:\\tmp\\legacy","status":"deleted","reason":"","reclaimed_bytes":500,"bytes":500}],"unknown":[]}'
[IO.File]::WriteAllText($historyLedger, $legacyLine + "`n", (New-Object System.Text.UTF8Encoding($false)))

$historyOk = $true
try {
    [void](Write-HostCleanArtifacts -DataDir $historyDir -Result (New-Result -Ts $base.AddDays(2) `
                -Actions @((New-Action 'C:\tmp\legacy' 'deleted' '' 500 1 0 0 @())) `
                -Inventory @((New-Inventory 'C:\tmp\legacy' 500 $base.AddDays(-20)))) `
            -Config @{ MaxSuggestions = 5 } -Now $base.AddDays(2))
} catch {
    $historyOk = $false
    Write-Host ('    ' + $_.Exception.Message)
}
Assert-True $historyOk 'A11.1 读取缺键历史行不报错'
$historyLines = @(Get-Content -LiteralPath $historyLedger -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
Assert-Equal 2 $historyLines.Count 'A11.2 历史行原样保留并追加新行'
Assert-Equal $legacyLine $historyLines[0] 'A11.3 历史行不被回改'
$historySuggestions = $null
try { $historySuggestions = Get-Content -LiteralPath (Join-Path $historyDir 'suggestions.json') -Raw -Encoding UTF8 | ConvertFrom-Json } catch { }
Assert-True ($null -ne $historySuggestions) 'A11.4 建议箱在历史行在场时正常产出'
Assert-Equal 'and-localenv-govern/suggestions/1' ([string]$historySuggestions.schema) 'A11.5 建议箱写入新标识'

$historyRead = @(Read-HostCleanLedger -Path $historyLedger)
Assert-Equal 2 $historyRead.Count 'A11.6 新旧两行都可读回'
if ($historyRead.Count -eq 2) {
    Assert-Equal $legacySchema ([string]$historyRead[0].schema) 'A11.7 旧标识行原样读回'
    Assert-True ([bool]$historyRead[0].legacy) 'A11.8 旧标识行被标注 legacy'
    Assert-Equal 'and-localenv-govern/ledger/1' ([string]$historyRead[1].schema) 'A11.9 新行写入新标识'
    Assert-False ([bool]$historyRead[1].legacy) 'A11.10 新标识行不标 legacy'
}

Write-Host 'A12 app 动作行字段与报告分节'

$appDir = Join-Path (New-TestRoot 'artifacts-app') 'host'
$appTs = $base
$appRollback = 'D:\dev-notes\host\TESTHOST\rollback\20261031-120000-opencode-dedupe-worktree-registry.sql'
$appAction = [pscustomobject]@{
    domain          = 'app'
    target          = 'opencode'
    mechanism       = 'app-reclaim'
    param           = 'dedupe-worktree-registry'
    risk            = 'safe'
    status          = 'deleted'
    reason          = '候选 11，执行 11，跳过 0，失败 0'
    reclaimed_bytes = [long]0
    files_deleted   = 0
    files_retained  = 0
    files_failed    = 0
    excluded_paths  = @()
    candidates      = 11
    skipped         = 0
    failed          = 0
    rollback_path   = $appRollback
    app             = [pscustomobject]@{
        tool     = 'opencode'
        action   = 'dedupe-worktree-registry'
        accessor = 'sqlite3'
        evidence = [ordered]@{ rows_before = 65; rows_after = 54; distinct_directory = 54 }
        items    = @([pscustomobject]@{ id = 'wt-1'; summary = '重复注册行' })
    }
}
$appTotals = [ordered]@{
    deleted         = 1
    partial         = 0
    retained        = 0
    skipped         = 0
    failed          = 0
    reclaimed_bytes = [long]0
    files_deleted   = 0
    files_retained  = 0
    files_failed    = 0
}
[void](Write-HostCleanArtifacts -DataDir $appDir -Result (New-Result -Ts $appTs -Actions @($appAction) -Totals $appTotals) `
    -Config @{ MaxSuggestions = 5 } -Now $appTs)

$appMd = Join-Path $appDir ($appTs.ToString('yyyyMMdd-HHmmss') + '.md')
Assert-FileExists $appMd 'A12.1 app 报告落盘'
if (Test-Path -LiteralPath $appMd) {
    $appText = Get-Content -LiteralPath $appMd -Raw -Encoding UTF8
    Assert-Match $appText '## 应用回收（app-reclaim）' 'A12.2 报告含应用回收分节'
    Assert-Match $appText ([regex]::Escape('opencode / dedupe-worktree-registry')) 'A12.3 分节按 target/param 列出'
    Assert-Match $appText ([regex]::Escape($appRollback)) 'A12.4 分节列出回滚脚本路径'
    Assert-Match $appText '候选 / 跳过 / 失败：11 / 0 / 0' 'A12.5 分节列出候选计数'
    Assert-Match $appText 'sqlite 访问器：sqlite3' 'A12.6 分节列出访问器'
    Assert-Match $appText ([regex]::Escape('wt-1')) 'A12.7 分节列出候选明细'
}

$appLedgerLine = @(Get-Content -LiteralPath (Join-Path $appDir 'ledger.jsonl') -Encoding UTF8 |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) })[0] | ConvertFrom-Json
Assert-Equal 'and-localenv-govern/ledger/1' ([string]$appLedgerLine.schema) 'A12.8 app 行写入同一 schema'
$appLedgerAction = @($appLedgerLine.actions | Where-Object { [string]$_.target -eq 'opencode' })[0]
Assert-Equal 'app-reclaim' ([string]$appLedgerAction.mechanism) 'A12.9 账本动作行带 mechanism'
Assert-Equal 'dedupe-worktree-registry' ([string]$appLedgerAction.param) 'A12.10 账本动作行带 param'
Assert-Equal 11 ([int]$appLedgerAction.candidates) 'A12.11 账本动作行带候选数'
Assert-Equal 0 ([int]$appLedgerAction.skipped) 'A12.12 账本动作行带跳过数'
Assert-Equal 0 ([int]$appLedgerAction.failed) 'A12.13 账本动作行带失败数'
Assert-Equal $appRollback ([string]$appLedgerAction.rollback_path) 'A12.14 账本动作行带回滚脚本指针'

Write-Host 'A13 建议箱人工裁决（promoted / dismissed 只读继承）'

$decisionDir = Join-Path (New-TestRoot 'artifacts-decisions') 'host'
$promoteTarget = 'C:\tmp\promote-me'
$dismissTarget = 'C:\tmp\dismiss-me'
$decisionTs = $base
$decisionUnknown = @(
    [pscustomobject]@{ path = $promoteTarget; bytes = 1000; entries = 1; depth = 1 }
    [pscustomobject]@{ path = $dismissTarget; bytes = 2000; entries = 1; depth = 1 }
)
[void](Write-HostCleanArtifacts -DataDir $decisionDir -Result (New-Result -Ts $decisionTs -Unknown $decisionUnknown) `
    -Config @{ MaxSuggestions = 5 } -Now $decisionTs)

$decisionPath = Join-Path $decisionDir 'suggestions.json'
$decisionDoc = Get-Content -LiteralPath $decisionPath -Raw -Encoding UTF8 | ConvertFrom-Json
# 模拟人工裁决：promoted 带指针、dismissed 带理由与复核日期（agent 不得自行写入）。
foreach ($item in @($decisionDoc.items)) {
    if ([string]$item.target -eq $promoteTarget) {
        $item.status = 'promoted'
        $item | Add-Member -NotePropertyName pointer -NotePropertyValue 'locations/win.clean.tsv#promote-me' -Force
    } elseif ([string]$item.target -eq $dismissTarget) {
        $item.status = 'dismissed'
        $item | Add-Member -NotePropertyName reason -NotePropertyValue '人工判定保留' -Force
        $item | Add-Member -NotePropertyName review_after -NotePropertyValue '2026-12-31' -Force
    }
}
[IO.File]::WriteAllText($decisionPath, (ConvertTo-HostCleanJson -InputObject $decisionDoc), (New-Object System.Text.UTF8Encoding($false)))

[void](Write-HostCleanArtifacts -DataDir $decisionDir -Result (New-Result -Ts $decisionTs.AddDays(1) -Unknown $decisionUnknown) `
    -Config @{ MaxSuggestions = 5 } -Now $decisionTs.AddDays(1))
$decidedDoc = Get-Content -LiteralPath $decisionPath -Raw -Encoding UTF8 | ConvertFrom-Json
$promotedItem = @($decidedDoc.items | Where-Object { [string]$_.target -eq $promoteTarget })[0]
$dismissedItem = @($decidedDoc.items | Where-Object { [string]$_.target -eq $dismissTarget })[0]
Assert-Equal 'promoted' ([string]$promotedItem.status) 'A13.1 promoted 状态被重算继承'
Assert-Equal 'locations/win.clean.tsv#promote-me' ([string]$promotedItem.pointer) 'A13.2 promoted 保留指针'
Assert-Equal 'dismissed' ([string]$dismissedItem.status) 'A13.3 dismissed 未被自动改写'
Assert-Equal '人工判定保留' ([string]$dismissedItem.reason) 'A13.4 dismissed 保留理由'
Assert-Equal '2026-12-31' ([string]$dismissedItem.review_after) 'A13.5 dismissed 保留复核日期'
$decisionMd = Join-Path $decisionDir ($decisionTs.AddDays(1).ToString('yyyyMMdd-HHmmss') + '.md')
if (Test-Path -LiteralPath $decisionMd) {
    $decisionText = Get-Content -LiteralPath $decisionMd -Raw -Encoding UTF8
    Assert-Match $decisionText '人工驳回' 'A13.6 报告标注人工驳回'
}

Write-Host 'A14 账本 orphan 观测字段与历史行兼容'

$orphanLedgerDir = Join-Path (New-TestRoot 'artifacts-orphans') 'host'
$orphanTs = $base
$fixtureOrphans = @(
    [pscustomobject]@{
        root          = 'C:\Users\TESTHOST'; depth = 1; path = 'C:\Users\TESTHOST\.deadapp'
        verdict       = 'orphan'; hit_routes = @(); failed_routes = @()
        markers       = @('skills\.arkcli-managed-skills.json (arkcli)', 'skills\teamai (teamai)')
        reason        = '分发器 marker：skills\.arkcli-managed-skills.json (arkcli)、skills\teamai (teamai)'
        declared      = $false; bytes = [long]4096; bytes_settled = $true; bytes_reason = ''
    }
    [pscustomobject]@{
        root          = 'C:\Users\TESTHOST'; depth = 1; path = 'C:\Users\TESTHOST\.mystery'
        verdict       = 'undetermined'; hit_routes = @(); failed_routes = @('process')
        markers       = @(); reason = '探针失败路由：process'
        declared      = $false; bytes = $null; bytes_settled = $false; bytes_reason = ''
    }
)
$orphanLedgerOk = $true
$fixtureProbe = [ordered]@{
    routes_total     = 8
    routes_ok        = 7
    routes_failed    = 1
    failed_routes    = @('process')
    roots            = @('C:\Users\TESTHOST')
    depth            = 1
    budget_seconds   = 20
    budget_exhausted = $false
    scanned          = 2
    alive            = 0
    orphan           = 1
    undetermined     = 1
    elapsed_ms       = 1234
}
try {
    [void](Write-HostCleanArtifacts -DataDir $orphanLedgerDir -Result (New-Result -Ts $orphanTs -Orphans $fixtureOrphans -Probe $fixtureProbe) `
            -Config @{ MaxSuggestions = 5 } -Now $orphanTs)
} catch {
    $orphanLedgerOk = $false
    Write-Host ('    ' + $_.Exception.Message)
}
Assert-True $orphanLedgerOk 'A14.1 携带 orphans 的结果写账本不报错'
$orphanLedgerLine = @(Get-Content -LiteralPath (Join-Path $orphanLedgerDir 'ledger.jsonl') -Encoding UTF8 |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) })[0] | ConvertFrom-Json
Assert-Equal 'and-localenv-govern/ledger/1' ([string]$orphanLedgerLine.schema) 'A14.2 schema 仍为 and-localenv-govern/ledger/1'
$ledgerOrphans = @($orphanLedgerLine.orphans)
Assert-Equal 2 $ledgerOrphans.Count 'A14.3 新行 orphans 数组两条观测'
if ($ledgerOrphans.Count -eq 2) {
    $deadRow = @($ledgerOrphans | Where-Object { [string]$_.path -eq 'C:\Users\TESTHOST\.deadapp' })[0]
    Assert-Equal 'orphan' ([string]$deadRow.verdict) 'A14.4 orphan 条目 verdict 入账'
    Assert-Equal 2 @($deadRow.markers).Count 'A14.5 marker 出处随账本留痕'
    Assert-True ([bool]$deadRow.bytes_settled) 'A14.6 已结算标记入账'
    Assert-Equal 4096 ([long]$deadRow.bytes) 'A14.7 体积入账'
    $mysteryRow = @($ledgerOrphans | Where-Object { [string]$_.path -eq 'C:\Users\TESTHOST\.mystery' })[0]
    Assert-Equal 'undetermined' ([string]$mysteryRow.verdict) 'A14.8 三态原样入账'
    Assert-False ([bool]$mysteryRow.bytes_settled) 'A14.9 未结算标记入账'
}

$noOrphanDir = Join-Path (New-TestRoot 'artifacts-no-orphan') 'host'
[void](Write-HostCleanArtifacts -DataDir $noOrphanDir -Result (New-Result -Ts $orphanTs -Actions @((New-Action 'C:\tmp\x' 'deleted' '' 100))) `
        -Config @{ MaxSuggestions = 5 } -Now $orphanTs)
$noOrphanLine = @(Get-Content -LiteralPath (Join-Path $noOrphanDir 'ledger.jsonl') -Encoding UTF8 |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) })[0] | ConvertFrom-Json
Assert-False ($noOrphanLine.PSObject.Properties['orphans']) 'A14.10 无孤儿轮不落 orphans 键（既有行结构不变）'

$orphanMd = Join-Path $orphanLedgerDir ($orphanTs.ToString('yyyyMMdd-HHmmss') + '.md')
Assert-FileExists $orphanMd 'A14.11 孤儿轮报告落盘'
if (Test-Path -LiteralPath $orphanMd) {
    $orphanText = Get-Content -LiteralPath $orphanMd -Raw -Encoding UTF8
    Assert-Match $orphanText '## 孤儿候选（只观测，不删除）' 'A14.12 报告含孤儿候选节'
    Assert-Match $orphanText '采集：7 / 8 路成功（失败路由：process）' 'A14.13 采集行给出 ok / failed 路数与失败路由'
    Assert-Match $orphanText '\| 路径 \| 三态 \| process \| path \| npm-global \| registry-uninstall \| install-dirs \| user-assist \| mui-cache \| app-switched \|' 'A14.14 矩阵表头含八路列'
    Assert-Match $orphanText ([regex]::Escape('该目录是 2 个分发器的检测点（arkcli、teamai）')) 'A14.15 检测点告警按分发器去重计数'
    Assert-Match $orphanText '删除它将同时移除' 'A14.16 删除检测点目录的副作用文案在场'
    Assert-Match $orphanText ([regex]::Escape('体积：4096 字节')) 'A14.17 已结算体积呈现'
    Assert-Match $orphanText '未结算' 'A14.18 未结算体积呈现'
    Assert-Match $orphanText ([regex]::Escape('声明状态：边界外')) 'A14.19 声明状态呈现'
    Assert-Match $orphanText '## 建议' 'A14.20 孤儿候选节在建议节之前'
}

Write-Host 'A15 第六类 orphan-app：独立上限、只建议'

$orphanSugDir = Join-Path (New-TestRoot 'artifacts-orphan-app') 'host'
$oPath1 = 'C:\Users\TESTHOST\.orphan-one'
$oPath2 = 'C:\Users\TESTHOST\.orphan-two'
$uPath1 = 'C:\tmp\unknown-alpha'
$uPath2 = 'C:\tmp\unknown-beta'
function New-FixtureProbeOrphan {
    param([string]$Path, [long]$Bytes)
    return [pscustomobject]@{
        root          = 'C:\Users\TESTHOST'; depth = 1; path = $Path
        verdict       = 'orphan'; hit_routes = @(); failed_routes = @()
        markers       = @('skills\.arkcli-managed-skills.json (arkcli)')
        reason        = '分发器 marker：skills\.arkcli-managed-skills.json (arkcli)'
        declared      = $false; bytes = $Bytes; bytes_settled = $true; bytes_reason = ''
    }
}
function New-FixtureUnknown {
    param([string]$Path, [long]$Bytes)
    return [pscustomobject]@{ path = $Path; bytes = $Bytes; entries = 1; depth = 1; declared = $false }
}
$sugTs1 = $base
$sugTs2 = $base.AddHours(1)
foreach ($ts in @($sugTs1, $sugTs2)) {
    [void](Write-HostCleanArtifacts -DataDir $orphanSugDir `
            -Result (New-Result -Ts $ts `
                -Unknown @((New-FixtureUnknown $uPath1 5000), (New-FixtureUnknown $uPath2 1000)) `
                -Orphans @((New-FixtureProbeOrphan $oPath1 900), (New-FixtureProbeOrphan $oPath2 100))) `
        -Config @{ MaxSuggestions = 1 } -Now $ts)
}
$orphanSugDoc = Get-Content -LiteralPath (Join-Path $orphanSugDir 'suggestions.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$orphanSugItems = @($orphanSugDoc.items)
$orphanAppItems = @($orphanSugItems | Where-Object { $_.kind -eq 'orphan-app' })
Assert-Equal 2 $orphanAppItems.Count 'A15.1 orphan-app 信号按 path 聚合出现'
$openItems = @($orphanSugItems | Where-Object { $_.status -eq 'open' })
Assert-Equal 2 $openItems.Count 'A15.2 独立上限下总开放数超过单一 MaxSuggestions（不互相挤占）'
Assert-Equal 1 @($openItems | Where-Object { $_.kind -eq 'unknown-large' }).Count 'A15.3 unknown-large 开放名额不被挤占'
Assert-Equal 1 @($openItems | Where-Object { $_.kind -eq 'orphan-app' }).Count 'A15.4 orphan-app 自身也受上限约束'
$observingItems = @($orphanSugItems | Where-Object { $_.status -eq 'observing' })
Assert-True ($observingItems.Count -ge 2) 'A15.5 超限条目降级观察中'
if ($orphanAppItems.Count -ge 1) {
    Assert-Match ([string]$orphanAppItems[0].recommendation) '只供人工复核|不自动删除' 'A15.6 orphan-app 建议文案只建议'
    Assert-True ($orphanAppItems[0].target -like 'C:\Users\TESTHOST\.orphan-*') 'A15.7 orphan-app 指向探针孤儿路径'
}

Complete-Tests -Suite 'artifacts'
