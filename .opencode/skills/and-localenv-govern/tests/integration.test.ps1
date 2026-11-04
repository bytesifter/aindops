# ================================================================
# @component: and-localenv-govern/tests/integration
# @desc:      端到端验收——受控 fixture 上跑 report-only 与 apply 两档，
#              断言结果 JSON 可解析、报告与账本落盘、连续两次运行幂等、
#              空 catalog 全项 no-op 且不报错。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $here 'lib/entry.ps1')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$entry = Join-Path $skillRoot 'scripts/host-govern.ps1'
$now = [datetime]'2026-10-31T12:00:00'
$old = $now.AddDays(-60)
$recent = $now.AddHours(-2)

function Invoke-Entry {
    param([string[]]$ExtraArgs)
    $run = Invoke-HostGovernEntry -ScriptPath $entry -Arguments $ExtraArgs
    return [pscustomobject]@{ code = $run.code; output = $run.output; duration_ms = $run.duration_ms }
}

$root = New-TestRoot 'integration'
$staleDir = Join-Path $root 'cache-stale'
[void](New-TestFile (Join-Path $staleDir 'a.bin') ('a' * 4096) $old)
$activeDir = Join-Path $root 'cache-active'
[void](New-TestFile (Join-Path $activeDir 'new.bin') ('n' * 128) $recent)
$missingDir = Join-Path $root 'never-existed'

$catalog = Join-Path $root 'fixture.tsv'
$rows = @(
    "user`t$staleDir`tage-sweep`t-`tmedium`tuser`tno`t陈旧缓存"
    "user`t$activeDir`tage-sweep`t-`tmedium`tuser`tno`t活跃缓存"
    "user`t$missingDir`tage-sweep`t-`tmedium`tuser`tno`t未安装工具"
) -join "`n"
[IO.File]::WriteAllText($catalog, $rows + "`n", $utf8NoBom)

$dataRoot = Join-Path $root 'host'
$hostDir = Join-Path $dataRoot $env:COMPUTERNAME
$catalogArgs = @('-CatalogPath', $catalog, '-DataRoot', $dataRoot, '-Now', $now.ToString('o'))

Write-Host 'I1 report-only 端到端'

$run1 = Invoke-Entry -ExtraArgs (@('-Profile', 'report-only') + $catalogArgs)
Assert-Equal 0 $run1.code 'I1.1 report-only 退出码 0'
Assert-True (Test-Path -LiteralPath $staleDir) 'I1.2 report-only 不删除目标'

$resultPath = Join-Path $hostDir 'result.json'
$ledgerPath = Join-Path $hostDir 'ledger.jsonl'
$suggestionsPath = Join-Path $hostDir 'suggestions.json'
Assert-FileExists $resultPath 'I1.3 result.json 落盘'
Assert-FileExists $ledgerPath 'I1.4 ledger.jsonl 落盘'
Assert-FileExists $suggestionsPath 'I1.5 suggestions.json 落盘'
Assert-True (@(Get-ChildItem -LiteralPath $hostDir -Filter '*.md' -ErrorAction SilentlyContinue).Count -ge 1) 'I1.6 Markdown 报告落盘'

$parsed = $null
try { $parsed = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json } catch { }
Assert-True ($null -ne $parsed) 'I1.7 result.json 可解析'
Assert-Equal 'report-only' ([string]$parsed.profile) 'I1.8 结果档位为 report-only'
Assert-Equal 0 (@($parsed.clean.totals.deleted)) 'I1.9 report-only 删除计数为 0'
Assert-Equal 1 @(Get-Content -LiteralPath $ledgerPath -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }).Count 'I1.10 账本恰一条记录'

Write-Host 'I2 apply 端到端'

$run2 = Invoke-Entry -ExtraArgs (@('-Profile', 'apply') + $catalogArgs)
Assert-Equal 0 $run2.code 'I2.1 apply 退出码 0'
Assert-False (Test-Path -LiteralPath $staleDir) 'I2.2 陈旧目标被删除'
Assert-True (Test-Path -LiteralPath $activeDir) 'I2.3 活跃目标被保留'
Assert-Equal 2 @(Get-Content -LiteralPath $ledgerPath -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }).Count 'I2.4 账本增长到两条'
$parsed2 = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 1 ([int]$parsed2.clean.totals.deleted) 'I2.5 apply 删除一项'
Assert-Equal 4096 ([long]$parsed2.clean.totals.reclaimed_bytes) 'I2.6 回收量按子树字节记账'
$activeSkipped = @($parsed2.scan.skipped | Where-Object { [string]$_.target -eq $activeDir })
Assert-Equal 1 $activeSkipped.Count 'I2.7 活跃目标在扫描跳过清单中'
Assert-Match ([string]$activeSkipped[0].reason) '活跃' 'I2.8 活跃目标跳过原因指向活跃'

Write-Host 'I3 幂等重入'

$run3 = Invoke-Entry -ExtraArgs (@('-Profile', 'apply') + $catalogArgs)
Assert-Equal 0 $run3.code 'I3.1 第二次 apply 退出码 0'
Assert-True ($run3.output -notmatch 'Exception|error record|Unhandled') 'I3.2 第二次 apply 无异常输出'
Assert-Equal 3 @(Get-Content -LiteralPath $ledgerPath -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }).Count 'I3.3 账本增长到三条'
$parsed3 = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 0 ([int]$parsed3.clean.totals.deleted) 'I3.4 重入无新增删除'
Assert-Equal 0 ([int]$parsed3.clean.totals.failed) 'I3.5 重入无失败'

Write-Host 'I4 空 catalog 全项 no-op'

$emptyCatalog = Join-Path $root 'empty.tsv'
[IO.File]::WriteAllText($emptyCatalog, "domain`ttarget`tmechanism`tparam`trisk`tscope`televated`tnote`n", $utf8NoBom)
$emptyData = Join-Path $root 'host-empty'
$run4 = Invoke-Entry -ExtraArgs @('-Profile', 'apply', '-CatalogPath', $emptyCatalog, '-DataRoot', $emptyData, '-Now', $now.ToString('o'))
Assert-Equal 0 $run4.code 'I4.1 空 catalog 退出码 0'
$emptyResult = Get-Content -LiteralPath (Join-Path (Join-Path $emptyData $env:COMPUTERNAME) 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 0 (@($emptyResult.clean.actions).Count) 'I4.2 空 catalog 无动作'
Assert-Equal 0 ([int]$emptyResult.clean.totals.deleted) 'I4.3 空 catalog 零删除'
Assert-Equal 0 ([int]$emptyResult.catalog.rejected.Count) 'I4.4 空 catalog 无拒收'

Write-Host 'I5 migrate 端到端（与 clean 共用账本）'

$migSource = Join-Path $root 'mig-source'
[void](New-TestFile (Join-Path $migSource 'payload.bin') ('m' * 2048) $old)
$migDest = Join-Path $root 'mig-dest'
$migCatalog = Join-Path $root 'migrate.tsv'
$migRows = @(
    "domain`tsource`tmechanism`tparam`tdestination`tverify`trollback`trisk`tscope`televated`tnote"
    ("user`t" + $migSource + "`tmove-link`t-`t" + $migDest + "`tbytes+path`tmove-back`tmedium`tuser`tno`t集成迁移夹具")
) -join "`n"
[IO.File]::WriteAllText($migCatalog, $migRows + "`n", $utf8NoBom)
$migArgs = @('-CatalogPath', $migCatalog, '-DataRoot', $dataRoot, '-Now', $now.ToString('o'), '-Action', 'migrate')

$run5 = Invoke-Entry -ExtraArgs (@('-Profile', 'report-only') + $migArgs)
Assert-Equal 0 $run5.code 'I5.1 migrate report-only 退出码 0'
Assert-False (Test-Path -LiteralPath $migDest) 'I5.2 migrate report-only 不创建目标'
$migSourceItem = Get-Item -LiteralPath $migSource -Force -ErrorAction SilentlyContinue
Assert-True ($null -ne $migSourceItem -and [string]$migSourceItem.LinkType -ne 'Junction') 'I5.3 migrate report-only 源未搬移'
$parsed5 = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 'migrate' ([string]$parsed5.action) 'I5.4 结果动作字段为 migrate'
Assert-Equal 0 ([int]$parsed5.migrate.totals.migrated) 'I5.5 migrate report-only 迁移计数为 0'
$precheckAction = @($parsed5.migrate.actions)[0]
Assert-True ($null -ne $precheckAction.precheck) 'I5.6 预检结论随动作落盘'
Assert-Equal 'True' ([string]$precheckAction.precheck.space_ok) 'I5.7 预检记录空间结论'
$migMarkdown = @(Get-ChildItem -LiteralPath $hostDir -Filter '*.md' | Sort-Object LastWriteTime)[-1].FullName
Assert-Match ([string](Get-Content -LiteralPath $migMarkdown -Raw -Encoding UTF8)) '## 预检' 'I5.8 migrate 报告含预检节'

$run6 = Invoke-Entry -ExtraArgs (@('-Profile', 'apply') + $migArgs)
Assert-Equal 0 $run6.code 'I5.9 migrate apply 退出码 0'
Assert-True (Test-Path -LiteralPath (Join-Path $migDest 'payload.bin')) 'I5.10 数据搬到目标'
$migSourceItem = Get-Item -LiteralPath $migSource -Force -ErrorAction SilentlyContinue
Assert-True ($null -ne $migSourceItem -and [string]$migSourceItem.LinkType -eq 'Junction') 'I5.11 原路径为目录联接'
$parsed6 = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 1 ([int]$parsed6.migrate.totals.migrated) 'I5.12 apply 迁移一项'
Assert-Equal 0 ([int]$parsed6.migrate.totals.failed) 'I5.13 apply 无失败'

Write-Host 'I6 migrate 幂等重入'

$run7 = Invoke-Entry -ExtraArgs (@('-Profile', 'apply') + $migArgs)
Assert-Equal 0 $run7.code 'I6.1 第二次 migrate apply 退出码 0'
Assert-True ($run7.output -notmatch 'Exception|error record|Unhandled') 'I6.2 重入无异常输出'
$parsed7 = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 0 ([int]$parsed7.migrate.totals.migrated) 'I6.3 重入无新增迁移'
Assert-Equal 0 ([int]$parsed7.migrate.totals.failed) 'I6.4 重入无失败'
Assert-True (Test-Path -LiteralPath (Join-Path $migDest 'payload.bin')) 'I6.5 重入后目标数据仍在'

Write-Host 'I7 空 migrate catalog 全项 no-op'

$run8 = Invoke-Entry -ExtraArgs @('-Profile', 'apply', '-Action', 'migrate', '-CatalogPath', $emptyCatalog, '-DataRoot', $emptyData, '-Now', $now.ToString('o'))
Assert-Equal 0 $run8.code 'I7.1 空 migrate catalog 退出码 0'
$emptyMigrate = Get-Content -LiteralPath (Join-Path (Join-Path $emptyData $env:COMPUTERNAME) 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 'migrate' ([string]$emptyMigrate.action) 'I7.2 空迁移结果动作字段为 migrate'
Assert-Equal 0 (@($emptyMigrate.migrate.actions).Count) 'I7.3 空 migrate catalog 无动作'

Write-Host 'I8 账本双动作记账'

$ledgerLines = @(Get-Content -LiteralPath $ledgerPath -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
$ledgerRecords = @($ledgerLines | ForEach-Object { $_ | ConvertFrom-Json })
$cleanRecords = @($ledgerRecords | Where-Object { [string]$_.action -eq 'clean' })
$migrateRecords = @($ledgerRecords | Where-Object { [string]$_.action -eq 'migrate' })
Assert-True ($cleanRecords.Count -ge 1) 'I8.1 账本含 clean 记录'
Assert-True ($migrateRecords.Count -ge 2) 'I8.2 账本含 migrate 记录'
Assert-Equal $ledgerLines.Count ($cleanRecords.Count + $migrateRecords.Count) 'I8.3 每条账本记录都带合法 action'
$schemaLine = @($ledgerLines | Select-Object -Last 1) | ForEach-Object { $_ | ConvertFrom-Json }
Assert-Match ([string]$schemaLine.totals.PSObject.Properties.Name -join ',') 'migrated' 'I8.4 migrate 账本行含迁移合计'

Write-Host 'I9 file-sweep 端到端'

$sweepRoot = Join-Path $root 'sweep-e2e'
$sweepCache = Join-Path $sweepRoot 'cache'
[void](New-TestFile (Join-Path $sweepCache 'old-1.bin') ('a' * 100) $old)
[void](New-TestFile (Join-Path $sweepCache 'old-2.bin') ('b' * 200) $old)
[void](New-TestFile (Join-Path $sweepCache 'fresh.bin') ('c' * 300) $recent)
$sweepCatalog = Join-Path $sweepRoot 'sweep.tsv'
[IO.File]::WriteAllText($sweepCatalog, @(
        "domain`ttarget`tmechanism`tparam`trisk`tscope`televated`tnote",
        ("user`t" + $sweepCache + "`tfile-sweep`t-`tmedium`tuser`tno`t文件粒度集成夹具"),
        ''
    ) -join "`n", $utf8NoBom)
$sweepData = Join-Path $sweepRoot 'host'
$sweepHostDir = Join-Path $sweepData $env:COMPUTERNAME
$sweepArgs = @('-CatalogPath', $sweepCatalog, '-DataRoot', $sweepData, '-Now', $now.ToString('o'))

$sweepRun1 = Invoke-Entry -ExtraArgs (@('-Profile', 'report-only') + $sweepArgs)
Assert-Equal 0 $sweepRun1.code 'I9.1 file-sweep report-only 退出码 0'
Assert-True (Test-Path -LiteralPath (Join-Path $sweepCache 'old-1.bin')) 'I9.2 report-only 不删除任何文件'
$sweepResult1 = Get-Content -LiteralPath (Join-Path $sweepHostDir 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 0 ([int]$sweepResult1.clean.totals.files_deleted) 'I9.3 report-only 文件删除计数为 0'
Assert-Equal 1 @($sweepResult1.scan.candidates | Where-Object { [string]$_.target -eq $sweepCache }).Count 'I9.4 可删文件使目标进候选'
$sweepCand = @($sweepResult1.scan.candidates | Where-Object { [string]$_.target -eq $sweepCache })
if ($sweepCand.Count -eq 1) {
    Assert-Equal 2 ([int]$sweepCand[0].stale_files) 'I9.5 候选携带可删文件数'
    Assert-Equal 300 ([long]$sweepCand[0].stale_bytes) 'I9.6 候选携带预估回收字节'
}

$sweepRun2 = Invoke-Entry -ExtraArgs (@('-Profile', 'apply') + $sweepArgs)
Assert-Equal 0 $sweepRun2.code 'I9.7 file-sweep apply 退出码 0'
Assert-False (Test-Path -LiteralPath (Join-Path $sweepCache 'old-1.bin')) 'I9.8 过门文件被删除'
Assert-False (Test-Path -LiteralPath (Join-Path $sweepCache 'old-2.bin')) 'I9.9 过门文件全部删除'
Assert-True (Test-Path -LiteralPath (Join-Path $sweepCache 'fresh.bin')) 'I9.10 未过门文件保留'
Assert-True (Test-Path -LiteralPath $sweepCache) 'I9.11 目标目录保留'
$sweepResult2 = Get-Content -LiteralPath (Join-Path $sweepHostDir 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$sweepAction = @($sweepResult2.clean.actions)[0]
Assert-Equal 'partial' ([string]$sweepAction.status) 'I9.12 混合结果记 partial'
Assert-Equal 2 ([int]$sweepAction.files_deleted) 'I9.13 结果记录文件删除数'
Assert-Equal 1 ([int]$sweepAction.files_retained) 'I9.14 结果记录文件保留数'
Assert-Equal 0 ([int]$sweepAction.files_failed) 'I9.15 结果记录文件失败数'
Assert-Equal 300 ([long]$sweepAction.reclaimed_bytes) 'I9.16 回收字节与实删一致'
Assert-Equal 2 ([int]$sweepResult2.clean.totals.files_deleted) 'I9.17 合计文件删除数与条目一致'
Assert-Equal 1 ([int]$sweepResult2.clean.totals.partial) 'I9.18 合计 partial 计数为 1'

$sweepLedger = @(Get-Content -LiteralPath (Join-Path $sweepHostDir 'ledger.jsonl') -Encoding UTF8 | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
Assert-Equal 2 $sweepLedger.Count 'I9.19 report-only 与 apply 各追加一行账本'
$sweepLedgerLast = $sweepLedger[$sweepLedger.Count - 1] | ConvertFrom-Json
Assert-Equal 'and-localenv-govern/ledger/1' ([string]$sweepLedgerLast.schema) 'I9.20 账本 schema 未变'
Assert-Equal 2 ([int]$sweepLedgerLast.totals.files_deleted) 'I9.21 账本文件删除合计与结果一致'
Assert-Equal 300 ([long]$sweepLedgerLast.totals.reclaimed_bytes) 'I9.22 账本回收字节与结果一致'
Assert-FileExists (Join-Path $sweepHostDir 'suggestions.json') 'I9.23 建议箱照常产出'

Write-Host 'I10 migrate 共用门（声明面 → 入口 → 执行层）'

$gateRoot = Join-Path $root 'mig-gate'
$denyDir = Join-Path $gateRoot 'denied-cache'
[void](New-TestFile (Join-Path $denyDir 'payload.bin') ('d' * 1024) $old)
$highDir = Join-Path $gateRoot 'high-cache'
[void](New-TestFile (Join-Path $highDir 'payload.bin') ('h' * 1024) $old)
$eleDir = Join-Path $gateRoot 'ele-cache'
[void](New-TestFile (Join-Path $eleDir 'payload.bin') ('e' * 1024) $old)
$denyDest = Join-Path $gateRoot 'deny-dest'
$highDest = Join-Path $gateRoot 'high-dest'
$eleDest = Join-Path $gateRoot 'ele-dest'

$gateCatalog = Join-Path $gateRoot 'migrate-gate.tsv'
$gateRows = @(
    "domain`tsource`tmechanism`tparam`tdestination`tverify`trollback`trisk`tscope`televated`tnote"
    ("user`t" + $denyDir + "`tmove-link`t-`t" + $denyDest + "`tbytes+path`tmove-back`tmedium`tuser`tno`tdeny-list 夹具")
    ("user`t" + $highDir + "`tmove-link`t-`t" + $highDest + "`tbytes+path`tmove-back`thigh`tuser`tno`t高风险档夹具")
    ("user`t" + $eleDir + "`tmove-link`t-`t" + $eleDest + "`tbytes+path`tmove-back`tmedium`tuser`tyes`t需提权夹具")
) -join "`n"
[IO.File]::WriteAllText($gateCatalog, $gateRows + "`n", $utf8NoBom)

$gateData = Join-Path $gateRoot 'host'
$gateHostDir = Join-Path $gateData $env:COMPUTERNAME
$gateDecl = Join-Path $gateRoot 'andops.yaml'
$gateDeclText = @(
    'skills:'
    '  and-localenv-govern:'
    '    profile: apply'
    '    high_risk: off'
    '    deny_list:'
    ('      - ' + $denyDir)
) -join "`n"
[IO.File]::WriteAllText($gateDecl, $gateDeclText + "`n", $utf8NoBom)

$gateArgs = @('-CatalogPath', $gateCatalog, '-DataRoot', $gateData, '-DeclarationPath', $gateDecl, '-Now', $now.ToString('o'), '-Action', 'migrate')

$run10 = Invoke-Entry -ExtraArgs $gateArgs
Assert-Equal 0 $run10.code 'I10.1 默认档迁移退出码 0'
$gateResult1 = Get-Content -LiteralPath (Join-Path $gateHostDir 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
Assert-Equal 0 ([int]$gateResult1.migrate.totals.migrated) 'I10.2 默认档三个夹具均未迁移'
$gateActions1 = @($gateResult1.migrate.actions)
$denyAct = @($gateActions1 | Where-Object { [string]$_.source -eq $denyDir })
$highAct = @($gateActions1 | Where-Object { [string]$_.source -eq $highDir })
$eleAct = @($gateActions1 | Where-Object { [string]$_.source -eq $eleDir })
Assert-Equal 1 $denyAct.Count 'I10.3 deny-list 夹具进入动作记录'
if ($denyAct.Count -eq 1) {
    Assert-Equal 'skipped' ([string]$denyAct[0].status) 'I10.4 deny-list 命中记跳过'
    Assert-Match ([string]$denyAct[0].reason) 'deny-list' 'I10.5 deny-list 原因可读'
}
Assert-Equal 1 $highAct.Count 'I10.6 高风险夹具进入动作记录'
if ($highAct.Count -eq 1) {
    Assert-Equal 'skipped' ([string]$highAct[0].status) 'I10.7 高风险档默认不执行'
    Assert-Match ([string]$highAct[0].reason) '高风险' 'I10.8 高风险原因可读'
}
Assert-Equal 1 $eleAct.Count 'I10.9 需提权夹具进入动作记录'
if ($eleAct.Count -eq 1) {
    Assert-Equal 'skipped' ([string]$eleAct[0].status) 'I10.10 无提权时降级为只报告'
    Assert-Match ([string]$eleAct[0].reason) '管理员' 'I10.11 提权门原因可读'
}
Assert-True (Test-Path -LiteralPath (Join-Path $denyDir 'payload.bin')) 'I10.12 deny-list 命中未搬移'
Assert-True (Test-Path -LiteralPath (Join-Path $highDir 'payload.bin')) 'I10.13 高风险档默认未搬移'
Assert-True (Test-Path -LiteralPath (Join-Path $eleDir 'payload.bin')) 'I10.14 无提权未搬移'
Assert-False (Test-Path -LiteralPath $highDest) 'I10.15 高风险档默认不创建目标'

$gateDeclOn = Join-Path $gateRoot 'andops-on.yaml'
$gateDeclOnText = @(
    'skills:'
    '  and-localenv-govern:'
    '    profile: apply'
    '    high_risk: on'
    '    deny_list:'
    ('      - ' + $denyDir)
) -join "`n"
[IO.File]::WriteAllText($gateDeclOn, $gateDeclOnText + "`n", $utf8NoBom)
$gateArgsOn = @('-CatalogPath', $gateCatalog, '-DataRoot', $gateData, '-DeclarationPath', $gateDeclOn, '-Now', $now.ToString('o'), '-Action', 'migrate')

$run11 = Invoke-Entry -ExtraArgs $gateArgsOn
Assert-Equal 0 $run11.code 'I10.16 声明开启高风险档后退出码 0'
$gateResult2 = Get-Content -LiteralPath (Join-Path $gateHostDir 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$highAct2 = @(@($gateResult2.migrate.actions) | Where-Object { [string]$_.source -eq $highDir })
if ($highAct2.Count -eq 1) { Assert-Equal 'migrated' ([string]$highAct2[0].status) 'I10.17 声明面开启后高风险档执行' }
Assert-True (Test-Path -LiteralPath (Join-Path $highDest 'payload.bin')) 'I10.18 高风险档数据搬到目标'
$denyAct2 = @(@($gateResult2.migrate.actions) | Where-Object { [string]$_.source -eq $denyDir })
if ($denyAct2.Count -eq 1) { Assert-Equal 'skipped' ([string]$denyAct2[0].status) 'I10.19 开启高风险档不放宽 deny-list 地板' }
Assert-True (Test-Path -LiteralPath (Join-Path $denyDir 'payload.bin')) 'I10.20 deny-list 地板仍未搬移'

Write-Host 'I11 存活探针端到端（report-only）'

$probeRoot = Join-Path $root 'probe-e2e'
$probeOrphanDir = Join-Path $probeRoot 'q7x-fixture-orphan-dir'
[void](New-TestFile (Join-Path $probeOrphanDir 'skills\.arkcli-managed-skills.json') '{}' $recent)
[void](New-TestFile (Join-Path $probeOrphanDir 'payload.bin') ('p' * 512) $recent)
$probeCatalog = Join-Path $root 'probe-empty.tsv'
[IO.File]::WriteAllText($probeCatalog, "domain`ttarget`tmechanism`tparam`trisk`tscope`televated`tnote`n", $utf8NoBom)
$probeData = Join-Path $root 'host-probe'
$probeHostDir = Join-Path $probeData $env:COMPUTERNAME
$probeArgs = @('-Profile', 'report-only', '-CatalogPath', $probeCatalog, '-DataRoot', $probeData, '-ProbeRoots', $probeRoot, '-Now', $now.ToString('o'))

$probeRun = Invoke-Entry -ExtraArgs $probeArgs
Assert-Equal 0 $probeRun.code 'I11.1 探针轮退出码 0'
Assert-FileExists (Join-Path $probeHostDir 'result.json') 'I11.2 result.json 落盘（产物一）'
Assert-True (@(Get-ChildItem -LiteralPath $probeHostDir -Filter '*.md' -ErrorAction SilentlyContinue).Count -ge 1) 'I11.3 Markdown 报告落盘（产物二）'
Assert-FileExists (Join-Path $probeHostDir 'ledger.jsonl') 'I11.4 ledger.jsonl 落盘（产物三）'
Assert-FileExists (Join-Path $probeHostDir 'suggestions.json') 'I11.5 suggestions.json 落盘（产物四）'

$probeParsed = $null
try { $probeParsed = Get-Content -LiteralPath (Join-Path $probeHostDir 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json } catch { }
Assert-True ($null -ne $probeParsed -and $null -ne $probeParsed.scan.orphans -and $null -ne $probeParsed.scan.probe) 'I11.6 result.json 含 orphans 与 probe 两字段'
$probeOrphanEntry = @($probeParsed.scan.orphans | Where-Object { [string]$_.path -eq $probeOrphanDir })
Assert-Equal 1 $probeOrphanEntry.Count 'I11.7 探针孤儿条目在位'
if ($probeOrphanEntry.Count -eq 1) {
    Assert-Equal 'orphan' ([string]$probeOrphanEntry[0].verdict) 'I11.8 真实八路下 marker 目录判 orphan'
    Assert-True (@($probeOrphanEntry[0].markers) -match 'arkcli').Count -ge 1 'I11.9 孤儿条目附 marker 出处'
}
Assert-Equal 0 @($probeParsed.clean.actions).Count 'I11.10 report-only 清理动作列表为空'
Assert-Equal 0 @($probeParsed.clean.actions | Where-Object { [string]$_.target -eq $probeOrphanDir }).Count 'I11.11 孤儿目录不在任何动作里'
Assert-Equal 0 @($probeParsed.scan.candidates | Where-Object { [string]$_.target -eq $probeOrphanDir }).Count 'I11.12 孤儿目录不进清理候选'
$probeSugDoc = $null
try { $probeSugDoc = Get-Content -LiteralPath (Join-Path $probeHostDir 'suggestions.json') -Raw -Encoding UTF8 | ConvertFrom-Json } catch { }
Assert-Equal 1 @($probeSugDoc.items | Where-Object { $_.kind -eq 'orphan-app' }).Count 'I11.13 建议箱出现 orphan-app 且动作仍为空（建议箱不参与执行）'
$probeMd = @(Get-ChildItem -LiteralPath $probeHostDir -Filter '*.md' | Sort-Object LastWriteTime)[-1].FullName
$probeMdText = Get-Content -LiteralPath $probeMd -Raw -Encoding UTF8
Assert-Match $probeMdText '## 孤儿候选（只观测，不删除）' 'I11.14 报告含孤儿候选节'
Assert-Match $probeMdText ([regex]::Escape($probeOrphanDir)) 'I11.15 孤儿候选节列出孤儿路径'

Write-Host 'I12 探针耗时回归'

$probeElapsed1 = [long]$probeParsed.scan.probe.elapsed_ms
Assert-True ($probeElapsed1 -le 3000) ('I12.1 探针整轮 ≤ 3 秒（实测 ' + $probeElapsed1 + ' ms）')

$bigDir = Join-Path $probeRoot 'q7x-big-files-dir'
[void](New-Item -ItemType Directory -Path $bigDir -Force)
for ($i = 0; $i -lt 5000; $i++) { [IO.File]::WriteAllText((Join-Path $bigDir ("f$i.bin")), 'x') }

$probeData2 = Join-Path $root 'host-probe2'
$probeRun2 = Invoke-Entry -ExtraArgs (@('-Profile', 'report-only', '-CatalogPath', $probeCatalog, '-DataRoot', $probeData2, '-ProbeRoots', $probeRoot, '-Now', $now.ToString('o')))
Assert-Equal 0 $probeRun2.code 'I12.2 加大文件量后退出码 0'
$probeParsed2 = Get-Content -LiteralPath (Join-Path (Join-Path $probeData2 $env:COMPUTERNAME) 'result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$probeElapsed2 = [long]$probeParsed2.scan.probe.elapsed_ms
Assert-True ($probeElapsed2 -le 3000) ('I12.3 文件量增长后仍 ≤ 3 秒（实测 ' + $probeElapsed2 + ' ms）')
$growthPct = 0
if ($probeElapsed1 -gt 0) { $growthPct = [math]::Abs($probeElapsed2 - $probeElapsed1) / $probeElapsed1 }
Assert-True ($growthPct -lt 0.5) ('I12.4 耗时不随文件数增长（' + $probeElapsed1 + ' → ' + $probeElapsed2 + ' ms，差 ' + [math]::Round($growthPct * 100, 1) + '%）')

Complete-Tests -Suite 'integration'
