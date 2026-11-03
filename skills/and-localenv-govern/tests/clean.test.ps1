# ================================================================
# @component: and-localenv-govern/tests/clean
# @desc:      清理执行（clean）契约——过门即删、删前复验、deny-list 地板、
#              单目标锁失败跳过继续、report-only 零删除、边界外永不删除。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $here 'lib/entry.ps1')
. (Join-Path $skillRoot 'scripts/lib/clean.ps1')

$now = [datetime]'2026-10-31T12:00:00'
$old = $now.AddDays(-60)
$recent = $now.AddHours(-1)

function New-Cand {
    param([string]$Target, [long]$Bytes, [string]$Mechanism = 'age-sweep', [string]$Param = '-', [string]$Risk = 'medium', [string]$Elevated = 'no', [string]$Domain = 'user', [string[]]$ExcludedPaths = @())
    return [pscustomobject]@{
        domain         = $Domain
        target         = $Target
        mechanism      = $Mechanism
        param          = $Param
        risk           = $Risk
        elevated       = $Elevated
        age_days       = 14
        bytes          = $Bytes
        entries        = 1
        max_last_write = $null
        truncated      = $false
        excluded_paths = @($ExcludedPaths)
    }
}

Write-Host 'K1 过门即删 / 保留 / 跳过 / 失败'

$root = New-TestRoot 'clean'
$deletable = Join-Path $root 'deletable'
[void](New-TestFile (Join-Path $deletable 'a.bin') ('a' * 1000) $old)
[void](New-TestFile (Join-Path $deletable 'b.bin') ('b' * 2000) $old)

$active = Join-Path $root 'active'
[void](New-TestFile (Join-Path $active 'old.bin') ('o' * 1000) $old)
[void](New-TestFile (Join-Path $active 'new.bin') ('n' * 100) $recent)

$denied = Join-Path $root 'denied'
[void](New-TestFile (Join-Path $denied 'keep.bin') ('k' * 1000) $old)

$locked = Join-Path $root 'locked'
[void](New-TestFile (Join-Path $locked 'busy.bin') ('l' * 1000) $old)

$outside = Join-Path $root 'outside'
[void](New-TestFile (Join-Path $outside 'x.bin') ('x' * 1000) $old)

$candidates = @(
    (New-Cand $deletable 3000)
    (New-Cand $active 1100)
    (New-Cand $denied 1000)
    (New-Cand $locked 1000)
    (New-Cand $outside 1000)
)
$boundary = @($deletable, $active, $denied, $locked)

$remover = {
    param($Path)
    if ($Path -eq $locked) { throw '文件被占用（锁）' }
    Remove-Item -LiteralPath $Path -Recurse -Force
}

$res = Invoke-HostCleanClean -Candidates $candidates -Boundary $boundary `
    -Config @{ AgeDays = 14; DenyList = @($denied); SubtreeCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover

$byTarget = @{}
foreach ($a in @($res.actions)) { $byTarget[[string]$a.target] = $a }

Assert-False (Test-Path -LiteralPath $deletable) 'K1.1 过门目标被删除'
Assert-Equal 'deleted' $byTarget[$deletable].status 'K1.2 删除动作状态为 deleted'
Assert-Equal 3000 $byTarget[$deletable].reclaimed_bytes 'K1.3 回收量按子树字节记账'

Assert-True (Test-Path -LiteralPath $active) 'K1.4 活跃目标被保留'
Assert-Equal 'retained' $byTarget[$active].status 'K1.5 保留动作状态为 retained'
Assert-Match ([string]$byTarget[$active].reason) '活跃' 'K1.6 保留原因指向活跃'

Assert-True (Test-Path -LiteralPath $denied) 'K1.7 deny-list 目标未被删除'
Assert-Equal 'skipped' $byTarget[$denied].status 'K1.8 deny-list 命中记为跳过'
Assert-Match ([string]$byTarget[$denied].reason) 'deny-list' 'K1.9 跳过原因指向 deny-list'

Assert-True (Test-Path -LiteralPath $locked) 'K1.10 锁失败目标未被删除'
Assert-Equal 'failed' $byTarget[$locked].status 'K1.11 锁失败记为 failed'
Assert-Match ([string]$byTarget[$locked].reason) '占用|锁' 'K1.12 失败原因保留原始信息'

Assert-True (Test-Path -LiteralPath $outside) 'K1.13 边界外目标未被删除'
Assert-Equal 'skipped' $byTarget[$outside].status 'K1.14 边界外记为跳过'
Assert-Match ([string]$byTarget[$outside].reason) '边界' 'K1.15 跳过原因指向边界'

Assert-Equal 1 $res.totals.deleted 'K1.16 totals.deleted 计数正确'
Assert-Equal 1 $res.totals.retained 'K1.17 totals.retained 计数正确'
Assert-Equal 2 $res.totals.skipped 'K1.18 totals.skipped 计数正确'
Assert-Equal 1 $res.totals.failed 'K1.19 totals.failed 计数正确'
Assert-Equal 3000 $res.totals.reclaimed_bytes 'K1.20 totals.reclaimed_bytes 正确'

Write-Host 'K2 删前复验'

$recheck = Join-Path $root 'recheck'
[void](New-TestFile (Join-Path $recheck 'old.bin') ('r' * 1000) $old)
$recheckCand = New-Cand $recheck 1000
[void](New-TestFile (Join-Path $recheck 'written-after-scan.bin') ('w' * 10) $recent)

$res2 = Invoke-HostCleanClean -Candidates @($recheckCand) -Boundary @($recheck) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover

Assert-True (Test-Path -LiteralPath $recheck) 'K2.1 扫描后被写入的目标被保留'
Assert-Equal 'retained' (@($res2.actions)[0]).status 'K2.2 复验未过门记为 retained'
Assert-Match ([string](@($res2.actions)[0]).reason) '活跃|复验' 'K2.3 复验原因可读'

Write-Host 'K3 report-only 零删除'

$ro = Join-Path $root 'report-only-target'
[void](New-TestFile (Join-Path $ro 'a.bin') ('q' * 1000) $old)

$res3 = Invoke-HostCleanClean -Candidates @((New-Cand $ro 1000)) -Boundary @($ro) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000 } `
    -Now $now -Profile 'report-only' -Elevated $false -Remover $remover

Assert-True (Test-Path -LiteralPath $ro) 'K3.1 report-only 不删除任何目标'
Assert-Equal 'retained' (@($res3.actions)[0]).status 'K3.2 report-only 动作记为 retained'
Assert-Match ([string](@($res3.actions)[0]).reason) '只读|report-only' 'K3.3 report-only 原因可读'
Assert-Equal 0 $res3.totals.deleted 'K3.4 report-only 删除计数为 0'
Assert-Equal 0 $res3.totals.reclaimed_bytes 'K3.5 report-only 回收量为 0'

Write-Host 'K4 deny-list 覆盖声明边界'

Assert-True (Test-HostCleanDenied -Target $denied -DenyList @($denied)) 'K4.1 精确命中 deny-list'
Assert-True (Test-HostCleanDenied -Target (Join-Path $denied 'deep/file.bin') -DenyList @($denied)) 'K4.2 子路径命中 deny-list'
Assert-False (Test-HostCleanDenied -Target $deletable -DenyList @($denied)) 'K4.3 无关路径不命中'

Write-Host 'K5 动作门：非 clean 不进入删除路径'

$gateTarget = Join-Path $root 'gate-target'
[void](New-TestFile (Join-Path $gateTarget 'gate.bin') ('g' * 1000) $old)
$res5 = Invoke-HostCleanClean -Candidates @((New-Cand $gateTarget 1000)) -Boundary @($gateTarget) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $false -Action 'migrate' -Remover $remover

Assert-True (Test-Path -LiteralPath $gateTarget) 'K5.1 动作为 migrate 时清理分支不删除任何目标'
Assert-Equal 0 $res5.totals.deleted 'K5.2 动作门后删除计数为 0'
Assert-Equal 'skipped' (@($res5.actions)[0]).status 'K5.3 动作门拦截记为 skipped'
Assert-Match ([string](@($res5.actions)[0]).reason) '动作' 'K5.4 动作门原因可读'

Write-Host 'K6 入口动作隔离：migrate 运行不触发清理'

$entry = Join-Path $skillRoot 'scripts/host-govern.ps1'
$isolationRoot = New-TestRoot 'clean-action-isolation'
$migrateSource = Join-Path $isolationRoot 'source-cache'
[void](New-TestFile (Join-Path $migrateSource 'payload.bin') ('m' * 2048) $old)
$migrateDestination = Join-Path $isolationRoot 'destination-cache'
$migrateCatalog = Join-Path $isolationRoot 'migrate.tsv'
[IO.File]::WriteAllText($migrateCatalog, @(
        "domain`tsource`tmechanism`tparam`tdestination`tverify`trollback`trisk`tscope`televated`tnote",
        ("user`t" + $migrateSource + "`tconfig-redirect`tsample.key`t" + $migrateDestination + "`tbytes+config`trestore-config`tmedium`tuser`tno`t动作隔离样本"),
        ''
    ) -join "`n", (New-Object System.Text.UTF8Encoding($false)))

$isolationRun = Invoke-HostGovernEntry -ScriptPath $entry -Arguments @(
    '-Action', 'migrate', '-Profile', 'report-only', '-CatalogPath', $migrateCatalog,
    '-DataRoot', (Join-Path $isolationRoot 'data'), '-Now', '2026-10-31T12:00:00'
)
Assert-Equal 0 $isolationRun.code ('K6.1 migrate report-only 退出码 0（实际 ' + $isolationRun.code + '）')
Assert-True (Test-Path -LiteralPath (Join-Path $migrateSource 'payload.bin')) 'K6.2 migrate 运行未删除源文件'
Assert-False (Test-Path -LiteralPath $migrateDestination) 'K6.3 migrate report-only 未创建目标'

Write-Host 'K7 file-sweep 只删文件不删目录'

$sweepRoot = New-TestRoot 'file-sweep'
$sweepDir = Join-Path $sweepRoot 'cache'
[void](New-TestFile (Join-Path $sweepDir 'a.bin') ('a' * 100) $old)
[void](New-TestFile (Join-Path $sweepDir 'sub/b.bin') ('b' * 200) $old)
$sweepChildDir = Join-Path $sweepDir 'sub'

$res7 = Invoke-HostCleanClean -Candidates @((New-Cand $sweepDir 300 -Mechanism 'file-sweep')) -Boundary @($sweepDir) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover

$act7 = @($res7.actions)[0]
Assert-False (Test-Path -LiteralPath (Join-Path $sweepDir 'a.bin')) 'K7.1 过门文件被删除'
Assert-False (Test-Path -LiteralPath (Join-Path $sweepChildDir 'b.bin')) 'K7.2 子目录内过门文件被删除'
Assert-True (Test-Path -LiteralPath $sweepDir) 'K7.3 目标目录自身保留'
Assert-True (Test-Path -LiteralPath $sweepChildDir) 'K7.4 空子目录保留'
Assert-Equal 'deleted' $act7.status 'K7.5 全部可删文件删成功记 deleted'
Assert-Equal 2 $act7.files_deleted 'K7.6 文件删除计数为 2'
Assert-Equal 0 $act7.files_retained 'K7.7 无保留文件时保留计数为 0'
Assert-Equal 300 $act7.reclaimed_bytes 'K7.8 回收字节只含实删文件'
Assert-Equal 2 $res7.totals.files_deleted 'K7.9 合计文件删除数正确'

Write-Host 'K8 未过门文件保留与 partial'

$partialDir = Join-Path $sweepRoot 'partial'
[void](New-TestFile (Join-Path $partialDir 'old.bin') ('o' * 400) $old)
[void](New-TestFile (Join-Path $partialDir 'fresh.bin') ('f' * 600) $recent)

$res8 = Invoke-HostCleanClean -Candidates @((New-Cand $partialDir 1000 -Mechanism 'file-sweep')) -Boundary @($partialDir) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover

$act8 = @($res8.actions)[0]
Assert-True (Test-Path -LiteralPath (Join-Path $partialDir 'fresh.bin')) 'K8.1 未过门文件原样保留'
Assert-False (Test-Path -LiteralPath (Join-Path $partialDir 'old.bin')) 'K8.2 过门文件被删除'
Assert-Equal 'partial' $act8.status 'K8.3 删一部分留一部分记 partial'
Assert-Equal 1 $act8.files_deleted 'K8.4 partial 携带删除计数'
Assert-Equal 1 $act8.files_retained 'K8.5 partial 携带保留计数'
Assert-Equal 0 $act8.files_failed 'K8.6 无失败时失败计数为 0'
Assert-Equal 400 $act8.reclaimed_bytes 'K8.7 回收字节不含保留文件'
Assert-Equal 1 $res8.totals.partial 'K8.8 合计 partial 计数正确'

Write-Host 'K9 重解析点不穿越'

$reparseDir = Join-Path $sweepRoot 'reparse'
$outsideDir = Join-Path $sweepRoot 'outside-target'
[void](New-TestFile (Join-Path $reparseDir 'inside.bin') ('i' * 100) $old)
[void](New-TestFile (Join-Path $outsideDir 'outside.bin') ('u' * 100) $old)
$junctionPath = Join-Path $reparseDir 'link'
$junctionOk2 = $true
try {
    [void](New-Item -ItemType Junction -Path $junctionPath -Target $outsideDir -ErrorAction Stop)
} catch {
    $junctionOk2 = $false
}
Assert-True $junctionOk2 'K9.1 测试夹具成功建立目录联接'
if ($junctionOk2) {
    $res9 = Invoke-HostCleanClean -Candidates @((New-Cand $reparseDir 200 -Mechanism 'file-sweep')) -Boundary @($reparseDir) `
        -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
        -Now $now -Profile 'apply' -Elevated $false -Remover $remover
    Assert-False (Test-Path -LiteralPath (Join-Path $reparseDir 'inside.bin')) 'K9.2 重解析点外的声明内文件被删除'
    Assert-True (Test-Path -LiteralPath (Join-Path $outsideDir 'outside.bin')) 'K9.3 重解析点指向的目标未被穿越删除'
    Assert-True (Test-Path -LiteralPath $junctionPath) 'K9.4 目录联接本身保留'
    Assert-Equal 1 (@($res9.actions)[0]).files_deleted 'K9.5 穿越范围不计入删除数'
}

Write-Host 'K10 单文件失败继续与全失败才记 failed'

$busyDir = Join-Path $sweepRoot 'busy'
$busyFile = Join-Path $busyDir 'busy.bin'
$freeFile = Join-Path $busyDir 'free.bin'
[void](New-TestFile $busyFile ('x' * 100) $old)
[void](New-TestFile $freeFile ('y' * 200) $old)
$handle = [IO.File]::Open($busyFile, 'Open', 'Read', 'None')
try {
    $res10 = Invoke-HostCleanClean -Candidates @((New-Cand $busyDir 300 -Mechanism 'file-sweep')) -Boundary @($busyDir) `
        -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
        -Now $now -Profile 'apply' -Elevated $false -Remover $remover
    $act10 = @($res10.actions)[0]
    Assert-True (Test-Path -LiteralPath $busyFile) 'K10.1 被占用文件保留'
    Assert-False (Test-Path -LiteralPath $freeFile) 'K10.2 同目录其余文件继续删除'
    Assert-Equal 'partial' $act10.status 'K10.3 部分成功记 partial'
    Assert-Equal 1 $act10.files_failed 'K10.4 失败文件计数为 1'
    Assert-Equal 1 $act10.files_deleted 'K10.5 成功文件计数为 1'
    Assert-Equal 200 $act10.reclaimed_bytes 'K10.6 回收字节不含失败文件'
} finally {
    $handle.Dispose()
}

$allBusyDir = Join-Path $sweepRoot 'all-busy'
$allBusyFile = Join-Path $allBusyDir 'only.bin'
[void](New-TestFile $allBusyFile ('z' * 100) $old)
$handle2 = [IO.File]::Open($allBusyFile, 'Open', 'Read', 'None')
try {
    $res11 = Invoke-HostCleanClean -Candidates @((New-Cand $allBusyDir 100 -Mechanism 'file-sweep')) -Boundary @($allBusyDir) `
        -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
        -Now $now -Profile 'apply' -Elevated $false -Remover $remover
    $act11 = @($res11.actions)[0]
    Assert-Equal 'failed' $act11.status 'K10.7 零成功且有失败记 failed'
    Assert-Equal 0 $act11.files_deleted 'K10.8 全失败时删除计数为 0'
    Assert-Equal 1 $act11.files_failed 'K10.9 全失败时失败计数为 1'
    Assert-Match ([string]$act11.reason) '删除失败' 'K10.10 失败原因可读'
} finally {
    $handle2.Dispose()
}

Write-Host 'K11 长路径删除'

$longBase = Join-Path $sweepRoot 'long'
[void](New-Item -ItemType Directory -Path $longBase -Force)
$deepDir = $longBase
while ($deepDir.Length -lt 245) { $deepDir = Join-Path $deepDir ('d' * 40) }
[void][IO.Directory]::CreateDirectory('\\?\' + $deepDir)
$longFile = Join-Path $deepDir 'payload-0123456789.bin'
[IO.File]::WriteAllText('\\?\' + $longFile, 'long-path-payload')
[IO.File]::SetLastWriteTime('\\?\' + $longFile, $old)
Assert-True ($longFile.Length -ge 260) ('K11.1 测试夹具路径超过 MAX_PATH（实际 ' + $longFile.Length + '）')

$resLong = Invoke-HostCleanClean -Candidates @((New-Cand $longBase 17 -Mechanism 'file-sweep')) -Boundary @($longBase) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 5000; FileCap = 5000 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover
$actLong = @($resLong.actions)[0]
Assert-False ([IO.File]::Exists('\\?\' + $longFile)) 'K11.2 长路径文件被删除'
Assert-Equal 1 $actLong.files_deleted 'K11.3 长路径删除计入成功计数'
Assert-Equal 0 $actLong.files_failed 'K11.4 长路径删除不计失败'

Write-Host 'K12 file_cap 触顶整体保留'

$capDir = Join-Path $sweepRoot 'file-cap'
for ($i = 1; $i -le 6; $i++) { [void](New-TestFile (Join-Path $capDir ("f$i.bin")) ('c' * 10) $old) }
$resCap = Invoke-HostCleanClean -Candidates @((New-Cand $capDir 60 -Mechanism 'file-sweep')) -Boundary @($capDir) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 3 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover
$actCap = @($resCap.actions)[0]
Assert-Equal 'retained' $actCap.status 'K12.1 触 file_cap 记 retained'
Assert-Equal 0 $actCap.files_deleted 'K12.2 触顶时不删已遍历到的文件'
Assert-Match ([string]$actCap.reason) '未判定' 'K12.3 触顶原因记为未判定'
Assert-Match ([string]$actCap.reason) 'file_cap' 'K12.4 未判定原因含 file_cap'
$capRemaining = @(Get-ChildItem -LiteralPath $capDir -File -Force)
Assert-Equal 6 $capRemaining.Count 'K12.5 触顶时全部文件保留'

Write-Host 'K13 排除集在执行期生效'

$exParent = Join-Path $sweepRoot 'ex-parent'
$exChild = Join-Path $exParent 'child'
[void](New-TestFile (Join-Path $exParent 'parent.bin') ('p' * 100) $old)
[void](New-TestFile (Join-Path $exChild 'child.bin') ('c' * 200) $old)
$resEx = Invoke-HostCleanClean -Candidates @((New-Cand $exParent 300 -Mechanism 'file-sweep' -ExcludedPaths @($exChild))) -Boundary @($exParent) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $false -Remover $remover
$actEx = @($resEx.actions)[0]
Assert-False (Test-Path -LiteralPath (Join-Path $exParent 'parent.bin')) 'K13.1 父条目自身文件被删除'
Assert-True (Test-Path -LiteralPath (Join-Path $exChild 'child.bin')) 'K13.2 被排除的子条目文件保留'
Assert-Equal 100 $actEx.reclaimed_bytes 'K13.3 回收字节不含被排除子树'
Assert-Equal 1 @($actEx.excluded_paths).Count 'K13.4 动作携带排除集供报告使用'

Write-Host 'K14 系统域拒绝文件粒度裸删'

$systemDir = Join-Path $sweepRoot 'system-file-sweep'
[void](New-TestFile (Join-Path $systemDir 'sys.bin') ('s' * 100) $old)
$resSys = Invoke-HostCleanClean -Candidates @((New-Cand $systemDir 100 -Mechanism 'file-sweep' -Domain 'system')) -Boundary @($systemDir) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000; FileCap = 1000 } `
    -Now $now -Profile 'apply' -Elevated $true -Remover $remover
$actSys = @($resSys.actions)[0]
Assert-True (Test-Path -LiteralPath (Join-Path $systemDir 'sys.bin')) 'K14.1 系统域 file-sweep 不删除任何文件'
Assert-Equal 'skipped' $actSys.status 'K14.2 系统域 file-sweep 被拦为跳过'

Write-Host 'K15 触达墙钟不记为完成'

$budgetRoot = Join-Path $sweepRoot 'budget'
for ($i = 1; $i -le 30; $i++) {
    $dir = Join-Path $budgetRoot ('d{0:D2}' -f $i)
    for ($j = 1; $j -le 20; $j++) { [void](New-TestFile (Join-Path $dir "f$j.bin") ('b' * 10) $old) }
}
$resBudget = Invoke-HostCleanClean -Candidates @((New-Cand $budgetRoot 6000 -Mechanism 'file-sweep')) -Boundary @($budgetRoot) `
    -Config @{ AgeDays = 14; DenyList = @(); SubtreeCap = 5000; FileCap = 5000; SubtreeSeconds = 1 } `
    -Now $now -Profile 'apply' -Elevated $false
$actBudget = @($resBudget.actions)[0]
$budgetLeft = @(Get-ChildItem -LiteralPath $budgetRoot -Recurse -File -Force).Count
Assert-Match ([string]$actBudget.reason) '墙钟' 'K15.1 触顶原因含墙钟'
if ($budgetLeft -gt 0) {
    Assert-Equal 'partial' $actBudget.status 'K15.2 有删除且仍有未处理文件时记 partial'
    Assert-True ($actBudget.files_deleted -gt 0) 'K15.3 已删除部分如实计入 files_deleted'
    Assert-True ($budgetLeft + $actBudget.files_deleted -eq 600) 'K15.4 未处理文件不重复计入已删除'
} else {
    # 机器快到 1 秒内删完时不构成触顶场景，只断言未误记失败。
    Assert-Equal 'deleted' $actBudget.status 'K15.2 未触顶时记 deleted（本机 1 秒内完成）'
}
Assert-Match ([string]$actSys.reason) '系统域' 'K14.3 跳过原因指向系统域禁裸删'

Complete-Tests -Suite 'clean'
