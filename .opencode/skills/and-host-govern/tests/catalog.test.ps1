# ================================================================
# @component: and-host-govern/tests/catalog
# @desc:      catalog 声明校验——两表存在且表名正确、清理表八列 /
#              迁移表十一列、域 / 机制 / scope 枚举、scope 与 elevated
#              不可互推、系统域禁 age-sweep、迁移表禁系统目录、
#              路径唯一、TSV 无 BOM；合法 / 非法两组样本断言非法行被拒收。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
. (Join-Path $here '_testlib.ps1')
. (Join-Path (Split-Path -Parent $here) 'scripts/lib/catalog.ps1')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function New-CleanRow {
    param(
        [string]$Domain = 'user', [string]$Target = '%TEMP%', [string]$Mechanism = 'age-sweep',
        [string]$Param = '-', [string]$Risk = 'medium', [string]$Scope = 'user',
        [string]$Elevated = 'no', [string]$Note = '用户临时目录'
    )
    return @($Domain, $Target, $Mechanism, $Param, $Risk, $Scope, $Elevated, $Note)
}

function New-MigrateRow {
    param(
        [string]$Domain = 'user', [string]$Source = '%LOCALAPPDATA%\pip\Cache',
        [string]$Mechanism = 'config-redirect', [string]$Param = '-',
        [string]$Destination = 'D:\host\pip-cache', [string]$Verify = 'bytes+config',
        [string]$Rollback = 'restore-config', [string]$Risk = 'medium',
        [string]$Scope = 'user', [string]$Elevated = 'no', [string]$Note = 'pip 缓存改道'
    )
    return @($Domain, $Source, $Mechanism, $Param, $Destination, $Verify, $Rollback, $Risk, $Scope, $Elevated, $Note)
}

Write-Host 'C1 两表存在且表名正确'

$skillRoot = Split-Path -Parent $here
$cleanPath = Get-HostCleanCatalogPath -OsName 'windows' -Kind 'clean' -SkillRoot $skillRoot
$migratePath = Get-HostCleanCatalogPath -OsName 'windows' -Kind 'migrate' -SkillRoot $skillRoot
Assert-FileExists $cleanPath 'C1.1 清理表存在'
Assert-FileExists $migratePath 'C1.2 迁移表存在'
Assert-True ($cleanPath -like '*win.clean.tsv') ('C1.3 清理表名为 win.clean.tsv（实际 ' + (Split-Path -Leaf $cleanPath) + '）')
Assert-True ($migratePath -like '*win.migrate.tsv') ('C1.4 迁移表名为 win.migrate.tsv（实际 ' + (Split-Path -Leaf $migratePath) + '）')

Write-Host 'C2 清理表八列与枚举'

$r = Test-HostCleanCatalogRow -Kind 'clean' -Fields (New-CleanRow) -LineNumber 2
Assert-True $r.ok ('C2.1 合法清理行通过（原因：' + $r.reason + '）')
Assert-Equal 'user' $r.entry.domain 'C2.2 域被解析'
Assert-Equal 'user' $r.entry.scope 'C2.3 scope 被解析'
Assert-Equal 'no' $r.entry.elevated 'C2.4 提权被解析'

foreach ($m in @('age-sweep', 'file-sweep', 'official-cmd', 'admin-gated', 'special')) {
    $row = if ($m -eq 'official-cmd') {
        New-CleanRow -Target 'D:\x' -Mechanism $m -Param 'cleanmgr /sagerun:1'
    } elseif ($m -eq 'special') {
        New-CleanRow -Target 'recycle-bin' -Mechanism $m -Param 'recycle-bin'
    } else {
        New-CleanRow -Mechanism $m
    }
    $chk = Test-HostCleanCatalogRow -Kind 'clean' -Fields $row -LineNumber 3
    Assert-True $chk.ok ('C2.5 清理机制 ' + $m + ' 被接受（原因：' + $chk.reason + '）')
}

$seven = @('user', '%TEMP%', 'age-sweep', '-', 'medium', 'no', '只有七列')
$chk = Test-HostCleanCatalogRow -Kind 'clean' -Fields $seven -LineNumber 4
Assert-False $chk.ok 'C2.6 七列行被拒收'
Assert-Match $chk.reason '列' 'C2.7 拒收原因指向列数'

$badDomain = New-CleanRow -Domain 'cache'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $badDomain -LineNumber 5).ok 'C2.8 未知域被拒收'
$badMech = New-CleanRow -Mechanism 'move-link'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $badMech -LineNumber 6).ok 'C2.9 迁移机制出现在清理表被拒收（跨族）'
$badRisk = New-CleanRow -Risk 'critical'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $badRisk -LineNumber 7).ok 'C2.10 未知风险档被拒收'
$badScope = New-CleanRow -Scope 'global'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $badScope -LineNumber 8).ok 'C2.11 未知 scope 被拒收'
$badElevated = New-CleanRow -Elevated 'admin'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $badElevated -LineNumber 9).ok 'C2.12 非 yes/no 提权列被拒收'
$emptyNote = New-CleanRow -Note ''
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $emptyNote -LineNumber 10).ok 'C2.13 空备注被拒收'
$sysBare = New-CleanRow -Domain 'system' -Target 'C:\Windows\Temp' -Mechanism 'age-sweep'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $sysBare -LineNumber 11).ok 'C2.14 系统域 age-sweep 被拒收'
$sysFileSweep = New-CleanRow -Domain 'system' -Target 'C:\Windows\Temp' -Mechanism 'file-sweep'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $sysFileSweep -LineNumber 12).ok 'C2.15 系统域 file-sweep 被拒收'
$virtualFileSweep = New-CleanRow -Target '-' -Mechanism 'file-sweep'
Assert-False (Test-HostCleanCatalogRow -Kind 'clean' -Fields $virtualFileSweep -LineNumber 13).ok 'C2.16 file-sweep 缺真实目录路径被拒收'
Assert-Match (Test-HostCleanCatalogRow -Kind 'clean' -Fields $virtualFileSweep -LineNumber 13).reason '目录路径' 'C2.17 拒收原因指向路径要求'

Write-Host 'C3 迁移表十一列与枚举'

$r = Test-HostCleanCatalogRow -Kind 'migrate' -Fields (New-MigrateRow) -LineNumber 2
Assert-True $r.ok ('C3.1 合法迁移行通过（原因：' + $r.reason + '）')
Assert-Equal 'config-redirect' $r.entry.mechanism 'C3.2 迁移机制被解析'
Assert-Equal 'D:\host\pip-cache' $r.entry.destination 'C3.3 目标列被解析'
Assert-Equal 'bytes+config' $r.entry.verify 'C3.4 校验列被解析'
Assert-Equal 'restore-config' $r.entry.rollback 'C3.5 回滚列被解析'
Assert-Equal 'user' $r.entry.scope 'C3.6 迁移行 scope 被解析'

foreach ($m in @('config-redirect', 'move-link', 'official-relocate')) {
    $chk = Test-HostCleanCatalogRow -Kind 'migrate' -Fields (New-MigrateRow -Mechanism $m) -LineNumber 3
    Assert-True $chk.ok ('C3.7 迁移机制 ' + $m + ' 被接受（原因：' + $chk.reason + '）')
}

$ten = @('user', 'D:\a', 'config-redirect', '-', 'D:\b', 'bytes', 'restore', 'medium', 'user', 'no')
Assert-False (Test-HostCleanCatalogRow -Kind 'migrate' -Fields $ten -LineNumber 4).ok 'C3.8 十列行被拒收'
$cleanMech = New-MigrateRow -Mechanism 'age-sweep'
Assert-False (Test-HostCleanCatalogRow -Kind 'migrate' -Fields $cleanMech -LineNumber 5).ok 'C3.9 清理机制出现在迁移表被拒收（跨族）'
$emptyDest = New-MigrateRow -Destination ''
Assert-False (Test-HostCleanCatalogRow -Kind 'migrate' -Fields $emptyDest -LineNumber 6).ok 'C3.10 空目标列被拒收'
$emptyVerify = New-MigrateRow -Verify ''
Assert-False (Test-HostCleanCatalogRow -Kind 'migrate' -Fields $emptyVerify -LineNumber 7).ok 'C3.11 空校验列被拒收'
$emptyRollback = New-MigrateRow -Rollback ''
Assert-False (Test-HostCleanCatalogRow -Kind 'migrate' -Fields $emptyRollback -LineNumber 8).ok 'C3.12 空回滚列被拒收'

foreach ($sysPath in @('C:\Windows', 'C:\Windows\WinSxS', 'C:\Windows\System32', 'C:\Windows\Installer', 'C:\Windows\System32\DriverStore')) {
    $row = New-MigrateRow -Source $sysPath
    $chk = Test-HostCleanCatalogRow -Kind 'migrate' -Fields $row -LineNumber 9
    Assert-False $chk.ok ('C3.13 系统目录被拒收：' + $sysPath)
    Assert-Match $chk.reason '系统目录' ('C3.14 拒收原因指向系统目录：' + $sysPath)
}

Write-Host 'C4 scope 与 elevated 不可互推'

$machineNoElevated = New-CleanRow -Target '%PROGRAMDATA%\Corp\Cache' -Scope 'machine' -Elevated 'no'
Assert-True (Test-HostCleanCatalogRow -Kind 'clean' -Fields $machineNoElevated -LineNumber 2).ok 'C4.1 machine 且无需提权被接受'
$userElevated = New-CleanRow -Target '%LOCALAPPDATA%\Locked\Cache' -Scope 'user' -Elevated 'yes'
Assert-True (Test-HostCleanCatalogRow -Kind 'clean' -Fields $userElevated -LineNumber 3).ok 'C4.2 user 且需提权被接受'

Write-Host 'C5 TSV 无 BOM'

foreach ($p in @($cleanPath, $migratePath)) {
    $bytes = [IO.File]::ReadAllBytes($p)
    $hasBom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    Assert-False $hasBom ('C5.1 ' + (Split-Path -Leaf $p) + ' 无 BOM')
}

Write-Host 'C6 真实表可读取且路径唯一'

$cleanRead = Read-HostCleanCatalog -Path $cleanPath -Kind 'clean'
Assert-True (@($cleanRead.entries).Count -gt 0) 'C6.1 清理表可读取且非空'
Assert-Equal 0 (@($cleanRead.rejected).Count) ('C6.2 清理表无拒收（实际 ' + @($cleanRead.rejected).Count + '）')
$cleanTargets = @($cleanRead.entries | ForEach-Object { [string]$_.target })
Assert-Equal $cleanTargets.Count (@($cleanTargets | Select-Object -Unique).Count) 'C6.3 清理表目标唯一'

$migrateRead = Read-HostCleanCatalog -Path $migratePath -Kind 'migrate'
Assert-True (@($migrateRead.entries).Count -gt 0) 'C6.4 迁移表可读取且非空'
Assert-Equal 0 (@($migrateRead.rejected).Count) ('C6.5 迁移表无拒收（实际 ' + @($migrateRead.rejected).Count + '）')
$migrateSources = @($migrateRead.entries | ForEach-Object { [string]$_.source })
Assert-Equal $migrateSources.Count (@($migrateSources | Select-Object -Unique).Count) 'C6.6 迁移表源路径唯一'

$tmp = Join-Path (New-TestRoot 'catalog') 'dup.tsv'
[IO.File]::WriteAllText($tmp, @(
        "domain`ttarget`tmechanism`tparam`trisk`tscope`televated`tnote",
        "user`t%TEMP%`tage-sweep`t-`tmedium`tuser`tno`t样本一",
        "user`t%TEMP%`tage-sweep`t-`tmedium`tuser`tno`t样本二",
        ''
    ) -join "`n", $utf8NoBom)
$dup = Read-HostCleanCatalog -Path $tmp -Kind 'clean'
Assert-Equal 1 (@($dup.entries).Count) 'C6.7 重复目标只保留一条'
Assert-Equal 1 (@($dup.rejected).Count) 'C6.8 重复目标被拒收记账'
Assert-Match ([string](@($dup.rejected)[0]).reason) '重复' 'C6.9 拒收原因指向重复'

Write-Host 'C7 整树可弃条目未变'

$wholeTreeTargets = @(
    '%LOCALAPPDATA%\CrashDumps',
    '%LOCALAPPDATA%\Microsoft\Windows\WER',
    '%LOCALAPPDATA%\pip\Cache'
)
foreach ($wt in $wholeTreeTargets) {
    $hit = @($cleanRead.entries | Where-Object { [string]$_.target_raw -eq $wt })
    Assert-Equal 1 $hit.Count ('C7 整树可弃条目存在：' + $wt)
    if ($hit.Count -eq 1) {
        Assert-Equal 'age-sweep' ([string]$hit[0].mechanism) ('C7 整树可弃条目仍为 age-sweep：' + $wt)
    }
}

Write-Host 'C8 诊断材料保留期与临时目录文案'

$diagnosticTargets = @(
    '%LOCALAPPDATA%\Microsoft\Windows\WER',
    '%LOCALAPPDATA%\CrashDumps'
)
foreach ($dt in $diagnosticTargets) {
    $hit = @($cleanRead.entries | Where-Object { [string]$_.target_raw -eq $dt })
    Assert-Equal 1 $hit.Count ('C8 诊断材料条目存在：' + $dt)
    if ($hit.Count -eq 1) {
        $param = [string]$hit[0].param
        $parsed = 0
        Assert-True ([int]::TryParse($param, [ref]$parsed) -and $parsed -gt 0) ('C8 诊断材料 param 为正整数：' + $dt + '（实际 ' + $param + '）')
        Assert-True ($parsed -ge 30) ('C8 诊断材料保留期不短于 30 天：' + $dt + '（实际 ' + $param + '）')
    }
}

$tempHit = @($cleanRead.entries | Where-Object { [string]$_.target_raw -eq '%TEMP%' })
Assert-Equal 1 $tempHit.Count 'C8 %TEMP% 条目存在'
if ($tempHit.Count -eq 1) {
    Assert-Equal 'file-sweep' ([string]$tempHit[0].mechanism) 'C8 %TEMP% 仍是逐文件机制'
    Assert-Match ([string]$tempHit[0].note) '逐文件' 'C8 %TEMP% 备注描述逐文件语义'
    Assert-False ([string]$tempHit[0].note -match '子树最大写入时间') 'C8 %TEMP% 备注不含整树话术'
}

$cleanRaw = Get-Content -LiteralPath $cleanPath -Raw -Encoding UTF8
Assert-Match $cleanRaw '用户域：age-sweep / file-sweep' 'C8 用户域分段注释覆盖两种机制'

Complete-Tests -Suite 'catalog'
