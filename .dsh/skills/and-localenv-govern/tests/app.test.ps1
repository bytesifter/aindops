# ================================================================
# @component: and-localenv-govern/tests/app
# @desc:      app-reclaim 适配器框架——sqlite 访问器探测与三种调用形态、
#              适配器三段式契约（三函数齐备 / 未知适配器 / 未知动作）、
#              report-only 只出候选、apply 产出回滚脚本、多条目互不影响、
#              路径门（边界 / deny-list）对 app 行不适用、高风险门仍生效。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
. (Join-Path $here '_testlib.ps1')
. (Join-Path (Split-Path -Parent $here) 'scripts/lib/app.ps1')
. (Join-Path (Split-Path -Parent $here) 'scripts/lib/clean.ps1')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$utf8Bom = New-Object System.Text.UTF8Encoding($true)

$fixtureAdapter = @'
function Get-AppActions {
    return @(
        [pscustomobject]@{ id = 'demo-write'; description = 'sample write' },
        [pscustomobject]@{ id = 'demo-empty'; description = 'zero candidates' }
    )
}

function Get-AppCandidates {
    param([string]$Action, [hashtable]$Context = @{})
    if ($Action -eq 'demo-empty') {
        return @{ candidates = @(); evidence = @{ rows = 0 } }
    }
    return @{
        candidates = @(
            [pscustomobject]@{ id = 'c1'; summary = 'candidate one'; evidence = @{ refs = 2 } },
            [pscustomobject]@{ id = 'c2'; summary = 'candidate two'; evidence = @{ refs = 1 } }
        )
        evidence   = @{ rows = 2; source = 'fixture' }
    }
}

function Invoke-AppAction {
    param([string]$Action, $Candidates = @(), [hashtable]$Context = @{})
    $dir = [string]$Context['rollback_dir']
    if (-not [string]::IsNullOrWhiteSpace($dir)) {
        if (-not (Test-Path -LiteralPath $dir)) { [void](New-Item -ItemType Directory -Path $dir -Force) }
        [IO.File]::WriteAllText((Join-Path $dir 'invoked.txt'), $Action, (New-Object System.Text.UTF8Encoding($false)))
    }
    $rollback = [string]$Context['rollback_path']
    if (-not [string]::IsNullOrWhiteSpace($rollback)) {
        [IO.File]::WriteAllText($rollback, "SELECT 1;`n", (New-Object System.Text.UTF8Encoding($false)))
    }
    return [pscustomobject]@{
        applied         = @($Candidates).Count
        skipped         = 0
        failed          = 0
        reclaimed_bytes = [long]0
        rollback_path   = $rollback
        reason          = 'fixture applied'
    }
}
'@

$brokenAdapter = @'
function Get-AppActions {
    return @([pscustomobject]@{ id = 'demo-write' })
}

function Get-AppCandidates {
    param([string]$Action, [hashtable]$Context = @{})
    return @{ candidates = @(); evidence = @{} }
}
'@

function New-FakeAdapter {
    param([string]$Name = 'demo', [string]$Body)
    $root = New-TestRoot 'app-adapter'
    [IO.File]::WriteAllText((Join-Path $root ($Name + '.ps1')), $Body, $utf8Bom)
    return $root
}

Write-Host 'A1 sqlite 访问器探测'

$accessor = Get-HostCleanSqliteAccessor
$kind = ''
if ($null -ne $accessor) { $kind = [string]$accessor.kind }
Assert-True ($null -ne $accessor) 'A1.1 本机探测到 sqlite 访问器'
Assert-True (@('sqlite3', 'node', 'bun') -contains $kind) ('A1.2 访问器类型在闭集内：' + $kind)

Write-Host 'A2 访问器三种形态（查询 / 写入 / 脚本重放）'

$dbDir = New-TestRoot 'app-db'
$dbPath = Join-Path $dbDir 'app.db'
$create = Invoke-HostCleanSqliteExec -Database $dbPath -Sql 'CREATE TABLE t (id TEXT, v TEXT)'
Assert-True $create.ok ('A2.1 建表成功（' + $create.error + '）')

$insert = Invoke-HostCleanSqliteExec -Database $dbPath -Sql 'INSERT INTO t (id, v) VALUES (?, ?)' -Parameters @('a', '中文值')
Assert-True $insert.ok ('A2.2 参数化写入成功（' + $insert.error + '）')
Assert-Equal 1 $insert.changes 'A2.3 影响行数为 1'

$rows = Invoke-HostCleanSqliteQuery -Database $dbPath -Sql 'SELECT id, v FROM t WHERE id = ?' -Parameters @('a')
Assert-Equal 1 @($rows).Count 'A2.4 参数化查询命中 1 行'
Assert-Equal '中文值' ([string]@($rows)[0].v) 'A2.5 非 ASCII 值往返无损'

$rollbackSql = Join-Path $dbDir 'rollback.sql'
[IO.File]::WriteAllText($rollbackSql, "INSERT INTO t (id, v) VALUES ('b', '回滚值');`n", $utf8NoBom)
$replay = Invoke-HostCleanSqliteScript -Database $dbPath -Path $rollbackSql
Assert-True $replay.ok ('A2.6 脚本重放成功（' + $replay.error + '）')
$countRows = Invoke-HostCleanSqliteQuery -Database $dbPath -Sql 'SELECT count(*) AS n FROM t'
Assert-Equal 2 ([int]@($countRows)[0].n) 'A2.7 回滚脚本写入生效'

$threw = $false
try { [void](Invoke-HostCleanSqliteQuery -Database $dbPath -Sql 'SELECT missing FROM missing_table') } catch { $threw = $true }
Assert-True $threw 'A2.8 非法查询抛错而非静默返回空'

Write-Host 'A3 适配器契约'

$adapterRoot = New-FakeAdapter -Body $fixtureAdapter
$contract = Test-HostCleanAppAdapterContract -Tool 'demo' -AdapterRoot $adapterRoot
Assert-True $contract.ok ('A3.1 三函数齐备（缺：' + ($contract.missing -join '、') + '）')
Assert-Equal 0 @($contract.missing).Count 'A3.2 无缺失函数'

$missingRoot = New-TestRoot 'app-adapter-empty'
$unknownAdapter = Test-HostCleanAppAdapterContract -Tool 'nosuch' -AdapterRoot $missingRoot
Assert-False $unknownAdapter.ok 'A3.3 未知适配器不通过契约'
Assert-Match $unknownAdapter.reason '未知适配器' 'A3.4 未知适配器原因可读'

$brokenRoot = New-FakeAdapter -Body $brokenAdapter
$brokenContract = Test-HostCleanAppAdapterContract -Tool 'demo' -AdapterRoot $brokenRoot
Assert-False $brokenContract.ok 'A3.5 缺 Invoke-AppAction 不通过契约'
Assert-Match $brokenContract.reason 'Invoke-AppAction' 'A3.6 缺失函数被点名'

$traversal = Get-HostCleanAppAdapterPath -Tool '..\..\etc' -AdapterRoot $adapterRoot
Assert-Equal '' $traversal 'A3.7 非小写标识的 target 不做路径拼接'

Write-Host 'A4 report-only 只出候选'

$rollbackDir = Join-Path (New-TestRoot 'app-rollback') 'rollback'
$candidate = [pscustomobject]@{
    domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'
    param = 'demo-write'; risk = 'safe'; elevated = 'no'
}
$reportOnly = Invoke-HostCleanAppReclaim -Candidate $candidate -Config @{ AgeDays = 14 } `
    -Profile 'report-only' -RollbackDir $rollbackDir -AdapterRoot $adapterRoot
Assert-Equal 'retained' ([string]$reportOnly.status) 'A4.1 report-only 状态为 retained'
Assert-Equal 2 ([int]$reportOnly.candidates) 'A4.2 report-only 给出候选数'
Assert-Equal '' ([string]$reportOnly.rollback_path) 'A4.3 report-only 不产出回滚脚本'
Assert-False (Test-Path -LiteralPath (Join-Path $rollbackDir 'invoked.txt')) 'A4.4 report-only 未调用执行函数'
Assert-Match ([string]$reportOnly.reason) '只读档' 'A4.5 report-only 原因可读'

Write-Host 'A5 apply 执行与回滚脚本'

$applied = Invoke-HostCleanAppReclaim -Candidate $candidate -Config @{ AgeDays = 14 } `
    -Profile 'apply' -RollbackDir $rollbackDir -AdapterRoot $adapterRoot
Assert-Equal 'deleted' ([string]$applied.status) 'A5.1 apply 状态为 deleted'
Assert-True (Test-Path -LiteralPath (Join-Path $rollbackDir 'invoked.txt')) 'A5.2 apply 调用了执行函数'
Assert-FileExists ([string]$applied.rollback_path) 'A5.3 回滚脚本已落盘'
Assert-Equal 2 ([int]$applied.applied) 'A5.4 执行计数与候选一致'

$emptyCandidate = [pscustomobject]@{
    domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'
    param = 'demo-empty'; risk = 'safe'; elevated = 'no'
}
$emptyRun = Invoke-HostCleanAppReclaim -Candidate $emptyCandidate -Config @{ AgeDays = 14 } `
    -Profile 'apply' -RollbackDir $rollbackDir -AdapterRoot $adapterRoot
Assert-Equal 'retained' ([string]$emptyRun.status) 'A5.5 零候选记 retained'
Assert-Equal 0 ([int]$emptyRun.candidates) 'A5.6 零候选计数为 0'

Write-Host 'A6 未知适配器 / 未知动作记 failed'

$unknownRun = Invoke-HostCleanAppReclaim -Candidate ([pscustomobject]@{
        domain = 'app'; scope = 'user'; target = 'nosuch'; mechanism = 'app-reclaim'
        param = 'demo-write'; risk = 'safe'; elevated = 'no'
    }) -Config @{ AgeDays = 14 } -Profile 'apply' -RollbackDir $rollbackDir -AdapterRoot $adapterRoot
Assert-Equal 'failed' ([string]$unknownRun.status) 'A6.1 未知适配器记 failed'
Assert-Match ([string]$unknownRun.reason) '未知适配器' 'A6.2 未知适配器原因可读'

$unknownAction = Invoke-HostCleanAppReclaim -Candidate ([pscustomobject]@{
        domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'
        param = 'never-declared'; risk = 'safe'; elevated = 'no'
    }) -Config @{ AgeDays = 14 } -Profile 'apply' -RollbackDir $rollbackDir -AdapterRoot $adapterRoot
Assert-Equal 'failed' ([string]$unknownAction.status) 'A6.3 未知动作记 failed'
Assert-Match ([string]$unknownAction.reason) '未知动作' 'A6.4 未知动作原因可读'

Write-Host 'A7 清理执行器接入（路径门旁路 / 风险门 / 单条失败不中止）'

$batch = @(
    [pscustomobject]@{ domain = 'app'; scope = 'user'; target = 'nosuch'; mechanism = 'app-reclaim'; param = 'demo-write'; risk = 'safe'; elevated = 'no' },
    [pscustomobject]@{ domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'; param = 'demo-write'; risk = 'safe'; elevated = 'no' }
)
$batchRun = Invoke-HostCleanClean -Candidates $batch -Boundary @('C:\nonexistent-boundary') `
    -Config @{ AgeDays = 14 } -Profile 'apply' -AppAdapterRoot $adapterRoot -RollbackDir $rollbackDir
Assert-Equal 2 @($batchRun.actions).Count 'A7.1 两条 app 候选都进入动作记录'
$unknownItem = @($batchRun.actions | Where-Object { [string]$_.target -eq 'nosuch' })[0]
$demoItem = @($batchRun.actions | Where-Object { [string]$_.target -eq 'demo' })[0]
Assert-Equal 'failed' ([string]$unknownItem.status) 'A7.2 未知适配器那条记 failed'
Assert-Equal 'deleted' ([string]$demoItem.status) 'A7.3 同批次其余条目继续执行'
Assert-False ([string]$demoItem.reason -match '边界外') 'A7.4 app 行不受路径边界门拦截'
Assert-Equal 2 ([int]$demoItem.candidates) 'A7.5 动作行带候选计数'
Assert-True (-not [string]::IsNullOrWhiteSpace([string]$demoItem.rollback_path)) 'A7.6 动作行带回滚脚本指针'

$deniedBatch = Invoke-HostCleanClean -Candidates @(
    [pscustomobject]@{ domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'; param = 'demo-write'; risk = 'safe'; elevated = 'no' }
) -Boundary @('C:\nonexistent-boundary') -Config @{ AgeDays = 14; DenyList = @('demo') } `
    -Profile 'apply' -AppAdapterRoot $adapterRoot -RollbackDir $rollbackDir
$deniedItem = @($deniedBatch.actions)[0]
Assert-False ([string]$deniedItem.reason -match 'deny-list') 'A7.7 app 行不受 deny-list 路径门拦截'

$highBatch = Invoke-HostCleanClean -Candidates @(
    [pscustomobject]@{ domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'; param = 'demo-write'; risk = 'high'; elevated = 'no' }
) -Boundary @('C:\nonexistent-boundary') -Config @{ AgeDays = 14 } `
    -Profile 'apply' -HighRisk $false -AppAdapterRoot $adapterRoot -RollbackDir $rollbackDir
$highItem = @($highBatch.actions)[0]
Assert-Equal 'skipped' ([string]$highItem.status) 'A7.8 高风险 app 行默认跳过'
Assert-Match ([string]$highItem.reason) '高风险' 'A7.9 高风险原因可读'

$reportBatch = Invoke-HostCleanClean -Candidates @(
    [pscustomobject]@{ domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'; param = 'demo-write'; risk = 'safe'; elevated = 'no' }
) -Boundary @('C:\nonexistent-boundary') -Config @{ AgeDays = 14 } `
    -Profile 'report-only' -AppAdapterRoot $adapterRoot -RollbackDir $rollbackDir
$reportItem = @($reportBatch.actions)[0]
Assert-Equal 'retained' ([string]$reportItem.status) 'A7.10 report-only 经执行器进 retained'
Assert-Equal 2 ([int]$reportItem.candidates) 'A7.11 report-only 仍给出候选计数'

Write-Host 'A8 扫描器把 app 行直接作为候选'

. (Join-Path (Split-Path -Parent $here) 'scripts/lib/scan.ps1')
$scan = Invoke-HostCleanScan -Platform 'windows' -Entries @(
    [pscustomobject]@{ domain = 'app'; scope = 'user'; target = 'demo'; mechanism = 'app-reclaim'; param = 'demo-write'; risk = 'safe'; elevated = 'no'; note = 'n' }
) -Config @{ AgeDays = 14; SubtreeCap = 1000; FileCap = 1000; SubtreeSeconds = 10 } -Now (Get-Date)
Assert-Equal 1 @($scan.candidates).Count 'A8.1 app 行进入候选'
Assert-Equal 0 @($scan.skipped).Count 'A8.2 app 行不被判为不存在'
Assert-Equal 0 ([int]$scan.totals.declared_targets) 'A8.3 app 目标不计入路径声明数'

Write-Host 'A9 opencode 适配器：worktree 注册表去重'

. (Join-Path (Split-Path -Parent $here) 'scripts/app/opencode.ps1')

$schemaSql = @'
CREATE TABLE project (
  id text PRIMARY KEY,
  worktree text NOT NULL,
  name text,
  time_created integer NOT NULL,
  time_updated integer NOT NULL,
  time_archived integer
);
CREATE TABLE worktree (
  project_id text NOT NULL,
  directory text NOT NULL,
  strategy text,
  time_created integer NOT NULL,
  PRIMARY KEY (project_id, directory)
);
CREATE TABLE session_v2 (
  id text PRIMARY KEY,
  project_id text NOT NULL,
  slug text NOT NULL,
  title text,
  directory text NOT NULL,
  time_updated integer NOT NULL,
  time_busy integer,
  time_archived integer
);
'@

function New-OpenCodeDb {
    $root = New-TestRoot 'opencode-db'
    $db = Join-Path $root 'opencode.db'
    $schemaPath = Join-Path $root 'schema.sql'
    [IO.File]::WriteAllText($schemaPath, $schemaSql, $utf8NoBom)
    $run = Invoke-HostCleanSqliteScript -Database $db -Path $schemaPath
    if (-not $run.ok) { throw ('建库失败：' + [string]$run.error) }
    return $db
}

function New-OpenCodeContext {
    param([string]$Database, [string]$Action, [string]$Profile = 'apply')
    $root = New-TestRoot ('opencode-rollback-' + $Action)
    [void](New-Item -ItemType Directory -Path $root -Force)
    return @{
        tool               = 'opencode'
        action             = $Action
        database           = $Database
        rollback_dir       = $root
        rollback_path      = (Join-Path $root ($Action + '.sql'))
        now                = [datetime]'2026-11-01T12:00:00'
        age_days           = 14
        active_window_days = 7
        profile            = $Profile
        accessor           = 'sqlite3'
        data_dir           = ''
    }
}

function Invoke-FixtureSql {
    param([string]$Database, [string]$Sql, [object[]]$Parameters = @())
    $run = Invoke-HostCleanSqliteExec -Database $Database -Sql $Sql -Parameters $Parameters
    if (-not $run.ok) { throw ('夹具写入失败：' + [string]$run.error) }
    return $run
}

$dedupeDb = New-OpenCodeDb
[void](Invoke-FixtureSql -Database $dedupeDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p1', 'D:\code\dup', 'dup', 1, 1, NULL)")
[void](Invoke-FixtureSql -Database $dedupeDb -Sql "INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES ('p1', 'D:\code\dup', NULL, 100)")
[void](Invoke-FixtureSql -Database $dedupeDb -Sql "INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES ('p1', 'D:/code/dup', NULL, 200)")
[void](Invoke-FixtureSql -Database $dedupeDb -Sql "INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES ('p1', 'D:\code\solo', NULL, 300)")

$dedupeCtx = New-OpenCodeContext -Database $dedupeDb -Action 'dedupe-worktree-registry'
$dedupeFound = Get-AppCandidates -Action 'dedupe-worktree-registry' -Context $dedupeCtx
Assert-Equal 1 @($dedupeFound.candidates).Count 'A9.1 斜杠方向重复只出一条候选'
Assert-Equal 'D:/code/dup' ([string]@($dedupeFound.candidates)[0].directory) 'A9.2 保留最早行、删除后写入的重复行'
$dedupeRun = Invoke-AppAction -Action 'dedupe-worktree-registry' -Candidates @($dedupeFound.candidates) -Context $dedupeCtx
Assert-Equal 1 ([int]$dedupeRun.applied) 'A9.3 去重执行 1 行'
Assert-FileExists ([string]$dedupeRun.rollback_path) 'A9.4 去重产出回滚脚本'
$afterDedupe = Invoke-HostCleanSqliteQuery -Database $dedupeDb -Sql 'SELECT count(*) AS n FROM worktree'
Assert-Equal 2 ([int]@($afterDedupe)[0].n) 'A9.5 去重后剩 2 行'
$dedupeReplay = Invoke-HostCleanSqliteScript -Database $dedupeDb -Path ([string]$dedupeRun.rollback_path)
Assert-True $dedupeReplay.ok ('A9.6 回滚脚本可重放（' + $dedupeReplay.error + '）')
$afterRollback = Invoke-HostCleanSqliteQuery -Database $dedupeDb -Sql 'SELECT count(*) AS n FROM worktree'
Assert-Equal 3 ([int]@($afterRollback)[0].n) 'A9.7 回滚后行数回到 3'

Write-Host 'A10 opencode 适配器：空壳 worktree 清理'

$emptyDb = New-OpenCodeDb
$emptyRoot = New-TestRoot 'opencode-worktrees'
$shellDir = Join-Path $emptyRoot 'shell'
$contentDir = Join-Path $emptyRoot 'has-content'
$gitDir = Join-Path $emptyRoot 'has-git'
[void](New-Item -ItemType Directory -Path $shellDir -Force)
[void](New-Item -ItemType Directory -Path $contentDir -Force)
[void](New-Item -ItemType Directory -Path $gitDir -Force)
[IO.File]::WriteAllText((Join-Path $contentDir 'keep.txt'), 'x', $utf8NoBom)
[IO.File]::WriteAllText((Join-Path $gitDir '.git'), 'gitdir: x', $utf8NoBom)
[void](Invoke-FixtureSql -Database $emptyDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p1', 'E:\empty', 'empty', 1, 1, NULL)")
foreach ($d in @($shellDir, $contentDir, $gitDir)) {
    [void](Invoke-FixtureSql -Database $emptyDb -Sql 'INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES (?, ?, NULL, 10)' -Parameters @('p1', $d))
}

$emptyCtx = New-OpenCodeContext -Database $emptyDb -Action 'drop-empty-worktrees'
$emptyFound = Get-AppCandidates -Action 'drop-empty-worktrees' -Context $emptyCtx
Assert-Equal 1 @($emptyFound.candidates).Count 'A10.1 只有 0 条目且无 .git 的目录入选'
Assert-Equal $shellDir ([string]@($emptyFound.candidates)[0].directory) 'A10.2 入选的是空壳目录'
$emptyEvidence = $emptyFound.evidence.retained
Assert-Equal 1 ([int]$emptyEvidence.has_git) 'A10.3 含 .git 的目录被保留'
Assert-Equal 1 ([int]$emptyEvidence.not_empty) 'A10.4 有内容的目录被保留'

$emptyRun = Invoke-AppAction -Action 'drop-empty-worktrees' -Candidates @($emptyFound.candidates) -Context $emptyCtx
Assert-Equal 1 ([int]$emptyRun.applied) 'A10.5 空壳目录清理 1 个'
Assert-False (Test-Path -LiteralPath $shellDir) 'A10.6 空壳目录已删除'
Assert-True (Test-Path -LiteralPath (Join-Path $contentDir 'keep.txt')) 'A10.7 有内容目录未被删'
Assert-True (Test-Path -LiteralPath (Join-Path $gitDir '.git')) 'A10.8 含 .git 的目录未被删'
$emptyReplay = Invoke-HostCleanSqliteScript -Database $emptyDb -Path ([string]$emptyRun.rollback_path)
Assert-True $emptyReplay.ok ('A10.9 回滚脚本可重放（' + $emptyReplay.error + '）')
$restoredRows = Invoke-HostCleanSqliteQuery -Database $emptyDb -Sql 'SELECT count(*) AS n FROM worktree'
Assert-Equal 3 ([int]@($restoredRows)[0].n) 'A10.10 回滚后注册行恢复为 3'

Write-Host 'A11 opencode 适配器：项目归档（只写 time_archived）'

$archiveDb = New-OpenCodeDb
$liveRoot = New-TestRoot 'opencode-live'
[IO.File]::WriteAllText((Join-Path $liveRoot '.git'), 'gitdir: x', $utf8NoBom)
$nowMs = [long]([DateTimeOffset]([datetime]'2026-11-01T12:00:00')).ToUnixTimeMilliseconds()
$oldMs = $nowMs - (30L * 86400000)
[void](Invoke-FixtureSql -Database $archiveDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p-active', 'D:\a', 'active', 1, 1, NULL)")
[void](Invoke-FixtureSql -Database $archiveDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p-idle', 'D:\b', 'idle', 1, 1, NULL)")
[void](Invoke-FixtureSql -Database $archiveDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p-live', 'D:\c', 'live', 1, 1, NULL)")
[void](Invoke-FixtureSql -Database $archiveDb -Sql "INSERT INTO session_v2 (id, project_id, slug, title, directory, time_updated, time_busy, time_archived) VALUES ('s1', 'p-active', 's1', 'busy', 'D:\a', ?, NULL, NULL)" -Parameters @($nowMs))
[void](Invoke-FixtureSql -Database $archiveDb -Sql "INSERT INTO session_v2 (id, project_id, slug, title, directory, time_updated, time_busy, time_archived) VALUES ('s2', 'p-idle', 's2', 'old', 'D:\b', ?, NULL, NULL)" -Parameters @($oldMs))
[void](Invoke-FixtureSql -Database $archiveDb -Sql 'INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES (?, ?, NULL, 10)' -Parameters @('p-live', $liveRoot))

$archiveCtx = New-OpenCodeContext -Database $archiveDb -Action 'archive-projects'
$archiveFound = Get-AppCandidates -Action 'archive-projects' -Context $archiveCtx
Assert-Equal 1 @($archiveFound.candidates).Count 'A11.1 只有无活跃引用的项目入选'
Assert-Equal 'p-idle' ([string]@($archiveFound.candidates)[0].project_id) 'A11.2 入选的是空闲项目'
Assert-Equal 1 ([int]$archiveFound.evidence.retained.active_sessions) 'A11.3 活跃会话项目被保留'
Assert-Equal 1 ([int]$archiveFound.evidence.retained.live_worktree) 'A11.4 活 worktree 项目被保留'

$archiveRun = Invoke-AppAction -Action 'archive-projects' -Candidates @($archiveFound.candidates) -Context $archiveCtx
Assert-Equal 1 ([int]$archiveRun.applied) 'A11.5 归档 1 个'
$archived = Invoke-HostCleanSqliteQuery -Database $archiveDb -Sql "SELECT time_archived FROM project WHERE id = 'p-idle'"
Assert-True ($null -ne @($archived)[0].time_archived) 'A11.6 time_archived 已写入'
$projectCount = Invoke-HostCleanSqliteQuery -Database $archiveDb -Sql 'SELECT count(*) AS n FROM project'
Assert-Equal 3 ([int]@($projectCount)[0].n) 'A11.7 项目行未被删除'
$archiveReplay = Invoke-HostCleanSqliteScript -Database $archiveDb -Path ([string]$archiveRun.rollback_path)
Assert-True $archiveReplay.ok ('A11.8 回滚脚本可重放（' + $archiveReplay.error + '）')
$unarchived = Invoke-HostCleanSqliteQuery -Database $archiveDb -Sql "SELECT time_archived FROM project WHERE id = 'p-idle'"
Assert-True ($null -eq @($unarchived)[0].time_archived) 'A11.9 回滚后 time_archived 恢复为 NULL'

Write-Host 'A12 opencode 适配器：孤儿会话归档'

$orphanDb = New-OpenCodeDb
[void](Invoke-FixtureSql -Database $orphanDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p-old', 'D:\old', 'old', 1, 1, 100)")
[void](Invoke-FixtureSql -Database $orphanDb -Sql "INSERT INTO project (id, worktree, name, time_created, time_updated, time_archived) VALUES ('p-live', 'D:\live', 'live', 1, 1, NULL)")
foreach ($i in 1..3) {
    $targetProject = $(if ($i -le 2) { 'p-old' } else { 'p-live' })
    [void](Invoke-FixtureSql -Database $orphanDb -Sql 'INSERT INTO session_v2 (id, project_id, slug, title, directory, time_updated, time_busy, time_archived) VALUES (?, ?, ?, NULL, ?, ?, NULL, NULL)' -Parameters @(('s' + [string]$i), $targetProject, ('slug' + [string]$i), 'D:\x', $oldMs))
}
[void](Invoke-FixtureSql -Database $orphanDb -Sql "UPDATE session_v2 SET time_archived = 100 WHERE id = 's1'")

$orphanCtx = New-OpenCodeContext -Database $orphanDb -Action 'reclaim-orphan-sessions'
$orphanFound = Get-AppCandidates -Action 'reclaim-orphan-sessions' -Context $orphanCtx
Assert-Equal 1 @($orphanFound.candidates).Count 'A12.1 只报告已归档项目下的未归档会话'
Assert-Equal 's2' ([string]@($orphanFound.candidates)[0].session_id) 'A12.2 已归档会话不在候选内'
$unknownActionThrew = $false
try { [void](Get-AppCandidates -Action 'orphan-nope' -Context $orphanCtx) } catch { $unknownActionThrew = $true }
Assert-True $unknownActionThrew 'A12.3 未知动作抛错而非静默返回空'

$orphanRun = Invoke-AppAction -Action 'reclaim-orphan-sessions' -Candidates @($orphanFound.candidates) -Context $orphanCtx
Assert-Equal 1 ([int]$orphanRun.applied) 'A12.4 归档孤儿会话 1 条'
$orphanReplay = Invoke-HostCleanSqliteScript -Database $orphanDb -Path ([string]$orphanRun.rollback_path)
Assert-True $orphanReplay.ok ('A12.5 回滚脚本可重放（' + $orphanReplay.error + '）')
$orphanRestored = Invoke-HostCleanSqliteQuery -Database $orphanDb -Sql "SELECT time_archived FROM session_v2 WHERE id = 's2'"
Assert-True ($null -eq @($orphanRestored)[0].time_archived) 'A12.6 回滚后会话恢复为未归档'

Write-Host 'A13 opencode 适配器：数据库备份裁剪（不可逆）'

$backupRoot = New-TestRoot 'opencode-backups'
$backupDb = Join-Path $backupRoot 'opencode.db'
[IO.File]::WriteAllText($backupDb, 'current', $utf8NoBom)
[IO.File]::WriteAllText((Join-Path $backupRoot 'opencode.db-wal'), 'wal', $utf8NoBom)
[IO.File]::WriteAllText((Join-Path $backupRoot 'opencode.db.bak-20260101-000000'), 'bak1', $utf8NoBom)
[IO.File]::WriteAllText((Join-Path $backupRoot 'opencode.db-wal.bak-20260102-000000'), 'bak2', $utf8NoBom)

$backupCtx = New-OpenCodeContext -Database $backupDb -Action 'prune-db-backups'
$backupFound = Get-AppCandidates -Action 'prune-db-backups' -Context $backupCtx
Assert-Equal 2 @($backupFound.candidates).Count 'A13.1 只匹配 .bak- 备份文件'
$backupNames = @($backupFound.candidates | ForEach-Object { [IO.Path]::GetFileName([string]$_.path) })
Assert-False ($backupNames -contains 'opencode.db') 'A13.2 当前库不在候选内'
Assert-False ($backupNames -contains 'opencode.db-wal') 'A13.3 当前 WAL 不在候选内'

$backupRun = Invoke-AppAction -Action 'prune-db-backups' -Candidates @($backupFound.candidates) -Context $backupCtx
Assert-Equal 2 ([int]$backupRun.applied) 'A13.4 备份文件删除 2 个'
Assert-True (Test-Path -LiteralPath $backupDb) 'A13.5 当前库仍在'
Assert-True (Test-Path -LiteralPath (Join-Path $backupRoot 'opencode.db-wal')) 'A13.6 当前 WAL 仍在'
Assert-Equal '' ([string]$backupRun.rollback_path) 'A13.7 不可逆动作不产出回滚脚本'

Complete-Tests -Suite 'app'
