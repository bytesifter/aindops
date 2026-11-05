# ================================================================
# @component: and-localenv-govern/tests/scan
# @desc:      观测（scan）契约——画像字段（字节数 / 条目数 / 子树最大
#              最后写入时间）、子树判据、缺项 no-op、非 Windows 不支持、
#              未知发现的大小与深度阈值。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $skillRoot 'scripts/lib/catalog.ps1')
. (Join-Path $skillRoot 'scripts/lib/probe.ps1')
. (Join-Path $skillRoot 'scripts/lib/scan.ps1')

function New-Entry {
    param([string]$Domain, [string]$Target, [string]$Mechanism = 'age-sweep', [string]$Param = '-', [string]$Risk = 'medium', [string]$Scope = 'user', [string]$Elevated = 'no')
    return [pscustomobject]@{
        domain     = $Domain
        scope      = $Scope
        target     = $Target
        target_raw = $Target
        mechanism  = $Mechanism
        param      = $Param
        risk       = $Risk
        elevated   = $Elevated
        note       = '测试条目'
        line       = 2
    }
}

$now = [datetime]'2026-10-31T12:00:00'
$old = $now.AddDays(-60)
$recent = $now.AddHours(-2)

$root = New-TestRoot 'scan'
$staleDir = Join-Path $root 'stale-cache'
[void](New-TestFile (Join-Path $staleDir 'a.bin') ('a' * 1000) $old)
[void](New-TestFile (Join-Path $staleDir 'b.bin') ('b' * 2000) $old)
[void](New-TestFile (Join-Path $staleDir 'sub/c.bin') ('c' * 3000) $old)
Set-TestTreeMtime -Path $staleDir -LastWrite $old

$activeDir = Join-Path $root 'active-cache'
[void](New-TestFile (Join-Path $activeDir 'old.bin') ('o' * 500) $old)
[void](New-TestFile (Join-Path $activeDir 'new.bin') ('n' * 500) $recent)
[IO.Directory]::SetLastWriteTime($activeDir, $old)

$missingDir = Join-Path $root 'not-installed'

$entries = @(
    (New-Entry 'user' $staleDir)
    (New-Entry 'user' $activeDir)
    (New-Entry 'user' $missingDir)
)

$config = @{
    AgeDays         = 14
    UnknownRoots    = @()
    ExtraPaths      = @()
    UnknownMinBytes = 1024
    ScanDepth       = 1
    SubtreeCap      = 1000
}

$scan = Invoke-HostCleanScan -Platform 'windows' -Entries $entries -Config $config -Now $now

Write-Host 'S1 画像字段'

$stale = @($scan.inventory | Where-Object { $_.target -eq $staleDir })
Assert-Equal 1 $stale.Count 'S1.1 陈旧目标进入画像'
if ($stale.Count -eq 1) {
    Assert-Equal 6000 $stale[0].bytes 'S1.2 画像累计字节数为子树文件之和'
    Assert-Equal 3 $stale[0].entries 'S1.3 画像累计条目数为子树文件数'
    Assert-True ($null -ne $stale[0].max_last_write) 'S1.4 画像含子树最大最后写入时间'
    Assert-Equal $old.ToString('yyyy-MM-dd') ([datetime]$stale[0].max_last_write).ToString('yyyy-MM-dd') 'S1.5 子树最大时间为最旧文件时间'
    Assert-Equal 1 @($scan.candidates | Where-Object { $_.target -eq $staleDir }).Count 'S1.6 过年龄门的目标进入候选'
}

Write-Host 'S2 子树判据'

$active = @($scan.inventory | Where-Object { $_.target -eq $activeDir })
Assert-Equal 1 $active.Count 'S2.1 活跃目标仍进画像'
if ($active.Count -eq 1) {
    Assert-True ($null -ne $active[0].max_last_write) 'S2.2 活跃目标有子树最大时间'
    Assert-False (Test-HostCleanAgeGate -MaxLastWrite $active[0].max_last_write -Now $now -AgeDays 14) 'S2.3 目录自身陈旧但含近期写入 → 不过年龄门'
}
Assert-Equal 0 @($scan.candidates | Where-Object { $_.target -eq $activeDir }).Count 'S2.4 活跃目标不进候选'
Assert-Equal 1 @($scan.skipped | Where-Object { $_.target -eq $activeDir -and $_.reason -match '活跃' }).Count 'S2.5 活跃目标记为跳过并说明原因'

Write-Host 'S3 缺项 no-op'

Assert-Equal 1 @($scan.skipped | Where-Object { $_.target -eq $missingDir -and $_.reason -match '不存在' }).Count 'S3.1 目标不存在记为跳过而非错误'
Assert-Equal 0 @($scan.inventory | Where-Object { $_.target -eq $missingDir }).Count 'S3.2 不存在目标不进画像'
Assert-True ($scan.supported) 'S3.3 缺项不影响 overall 运行'

Write-Host 'S4 非 Windows 平台'

$linux = Invoke-HostCleanScan -Platform 'linux' -Entries $entries -Config $config -Now $now
Assert-False $linux.supported 'S4.1 非 Windows 标记不支持'
Assert-Match ([string]$linux.reason) '不支持' 'S4.2 不支持原因显式说明'
Assert-Equal 0 @($linux.inventory).Count 'S4.3 非 Windows 不做画像'
Assert-Equal 0 @($linux.candidates).Count 'S4.4 非 Windows 产出零候选'

Write-Host 'S5 未知发现阈值'

$unknownRoot = Join-Path $root 'unknown-root'
[void](New-TestFile (Join-Path $unknownRoot 'big/data.bin') ('b' * 4096) $old)
[void](New-TestFile (Join-Path $unknownRoot 'small/data.bin') ('s' * 100) $old)
[void](New-TestFile (Join-Path $unknownRoot 'deep/lvl/big2/data.bin') ('d' * 4096) $old)

$config2 = @{
    AgeDays         = 14
    UnknownRoots    = @($unknownRoot)
    ExtraPaths      = @()
    UnknownMinBytes = 1024
    ScanDepth       = 1
    SubtreeCap      = 1000
}
$scan2 = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config $config2 -Now $now

$bigPath = Join-Path $unknownRoot 'big'
$smallPath = Join-Path $unknownRoot 'small'
$deepPath = Join-Path $unknownRoot 'deep'

Assert-Equal 1 @($scan2.unknown | Where-Object { $_.path -eq $bigPath }).Count 'S5.1 超过大小阈值的未知目录被发现'
Assert-Equal 0 @($scan2.unknown | Where-Object { $_.path -eq $smallPath }).Count 'S5.2 低于大小阈值的未知目录不报'
Assert-Equal 0 @($scan2.unknown | Where-Object { $_.path -eq (Join-Path $deepPath 'lvl') }).Count 'S5.3 超过深度阈值的未知目录不报'
Assert-Equal 1 @($scan2.unknown | Where-Object { $_.path -eq $deepPath }).Count 'S5.4 深度阈值内的目录照常报'
Assert-True (@($scan2.unknown).Count -ge 1) 'S5.5 未知发现可枚举'

Write-Host 'S6 已声明目标的子树不算未知'

$declaredEntry = New-Entry 'user' $unknownRoot
$scan3 = Invoke-HostCleanScan -Platform 'windows' -Entries @($declaredEntry) -Config $config2 -Now $now
Assert-Equal 0 @($scan3.unknown | Where-Object { $_.path -eq $bigPath }).Count 'S6.1 已声明目标子树内的目录不报未知'
Assert-Equal 0 @($scan3.unknown).Count 'S6.2 子树全部落在声明边界内时无未知发现'

Write-Host 'S7 部分已声明的父目录'

$declaredFile = Join-Path $bigPath 'data.bin'
$scan4 = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $declaredFile)) -Config $config2 -Now $now
Assert-Equal 0 @($scan4.unknown | Where-Object { $_.path -eq $bigPath }).Count 'S7.1 内部含已声明目标的父目录不进未知发现'
Assert-Equal 1 @($scan4.unknown | Where-Object { $_.path -eq $deepPath }).Count 'S7.2 完全未声明的目录照常报'

Write-Host 'S8 special 虚拟目标'

$specialEntry = New-Entry 'special' '-' -Mechanism 'special' -Param 'recycle-bin'
$scan5 = Invoke-HostCleanScan -Platform 'windows' -Entries @($specialEntry) -Config $config2 -Now $now
Assert-Equal 1 @($scan5.candidates | Where-Object { [string]$_.param -eq 'recycle-bin' }).Count 'S8.1 special 虚拟目标进候选'
Assert-Equal 0 @($scan5.skipped).Count 'S8.2 special 虚拟目标不因路径不存在被跳过'

Write-Host 'S9 目录环不死循环'

$cycleRoot = Join-Path $root 'cycle-root'
$cycleChild = Join-Path $cycleRoot 'child'
[void](New-TestFile (Join-Path $cycleChild 'payload.bin') ('p' * 512) $old)
$loopPath = Join-Path $cycleChild 'loop'
$junctionOk = $true
try {
    [void](New-Item -ItemType Junction -Path $loopPath -Target $cycleRoot -ErrorAction Stop)
} catch {
    $junctionOk = $false
}
Assert-True $junctionOk 'S9.1 测试夹具成功建立目录联接'
if ($junctionOk) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $cycleStat = Get-HostCleanSubtreeStat -Path $cycleRoot -MaxEntries 5000 -MaxDirectories 100 -MaxSeconds 20
    $sw.Stop()
    Assert-True ($sw.Elapsed.TotalSeconds -lt 20) ('S9.2 含环的子树遍历在墙钟上限内结束（实际 ' + [math]::Round($sw.Elapsed.TotalSeconds, 2) + 's）')
    Assert-False ([bool]$cycleStat.undetermined) 'S9.3 已访问集合去重后不判未判定'
    Assert-Equal 1 $cycleStat.entries 'S9.4 环内文件只计一次'
    Assert-Equal 512 $cycleStat.bytes 'S9.5 环内字节只计一次'
}

Write-Host 'S10 目录数上限记未判定'

$capRoot = Join-Path $root 'cap-root'
for ($i = 1; $i -le 6; $i++) {
    [void](New-TestFile (Join-Path $capRoot ("sub$i/data.bin")) ('c' * 100) $old)
}
$capStat = Get-HostCleanSubtreeStat -Path $capRoot -MaxEntries 5000 -MaxDirectories 3 -MaxSeconds 20
Assert-True ([bool]$capStat.undetermined) 'S10.1 目录数超上限标记未判定'
Assert-Match ([string]$capStat.reason) '目录' 'S10.2 未判定原因指向目录数上限'

$capConfig = @{
    AgeDays         = 14
    UnknownRoots    = @()
    ExtraPaths      = @()
    UnknownMinBytes = 1024
    ScanDepth       = 1
    SubtreeCap      = 2
    SubtreeSeconds  = 20
}
$capScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $capRoot)) -Config $capConfig -Now $now
Assert-Equal 0 @($capScan.candidates | Where-Object { $_.target -eq $capRoot }).Count 'S10.3 未判定目标不进候选'
Assert-Equal 1 @($capScan.skipped | Where-Object { $_.target -eq $capRoot -and $_.reason -match '未判定' }).Count 'S10.4 未判定目标记为跳过并说明原因'
Assert-Equal 0 @($capScan.inventory | Where-Object { $_.target -eq $capRoot }).Count 'S10.5 未判定目标不产出不可信的画像数字'

Write-Host 'S11 墙钟上限记未判定'

$clockRoot = Join-Path $root 'clock-root'
for ($i = 1; $i -le 200; $i++) {
    [void](New-TestFile (Join-Path $clockRoot ("f$i.bin")) ('x' * 10) $old)
}
$clockStat = Get-HostCleanSubtreeStat -Path $clockRoot -MaxEntries 5000 -MaxDirectories 5000 -MaxSeconds 0.000001
Assert-True ([bool]$clockStat.undetermined) 'S11.1 墙钟超上限标记未判定'
Assert-Match ([string]$clockStat.reason) '墙钟' 'S11.2 未判定原因指向墙钟上限'

Write-Host 'S12 按动作选表'

$cleanPath = Get-HostCleanCatalogPath -OsName 'windows' -Kind 'clean' -SkillRoot $skillRoot
$migratePath = Get-HostCleanCatalogPath -OsName 'windows' -Kind 'migrate' -SkillRoot $skillRoot
Assert-True ($cleanPath -ne $migratePath) 'S12.1 两动作指向不同表'
Assert-FileExists $cleanPath 'S12.2 clean 表存在'
Assert-FileExists $migratePath 'S12.3 migrate 表存在'

Write-Host 'S13 候选携带 scope'

$scopeCandidates = @($scan.candidates)
Assert-True ($scopeCandidates.Count -gt 0) 'S13.1 存在候选样本'
$badScopes = @($scopeCandidates | Where-Object { [string]$_.scope -notin @('user', 'machine') })
Assert-Equal 0 $badScopes.Count 'S13.2 每条候选的 scope 均在枚举内'

Write-Host 'S14 文件粒度判据'

$mixedDir = Join-Path $root 'mixed-cache'
[void](New-TestFile (Join-Path $mixedDir 'old-a.bin') ('a' * 1000) $old)
[void](New-TestFile (Join-Path $mixedDir 'old-b.bin') ('b' * 2000) $old)
[void](New-TestFile (Join-Path $mixedDir 'sub/fresh.bin') ('f' * 500) $recent)
[IO.Directory]::SetLastWriteTime($mixedDir, $recent)

$plainStat = Get-HostCleanSubtreeStat -Path $mixedDir
Assert-Equal 0 $plainStat.stale_files 'S14.1 未传新参数时 stale_files 为 0'
Assert-Equal 0 $plainStat.stale_bytes 'S14.2 未传新参数时 stale_bytes 为 0'
Assert-Equal 0 $plainStat.fresh_files 'S14.3 未传新参数时 fresh_files 为 0'
Assert-Equal 0 $plainStat.excluded_bytes 'S14.4 未传新参数时 excluded_bytes 为 0'

$fileStat = Get-HostCleanSubtreeStat -Path $mixedDir -AgeDays 14 -Now $now
Assert-Equal 2 $fileStat.stale_files 'S14.5 单文件判据只数过门文件'
Assert-Equal 3000 $fileStat.stale_bytes 'S14.6 过门字节只累计过门文件'
Assert-Equal 1 $fileStat.fresh_files 'S14.7 未过门文件计入 fresh_files'

$mixedScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $mixedDir -Mechanism 'file-sweep')) -Config $config -Now $now
Assert-Equal 1 @($mixedScan.candidates | Where-Object { $_.target -eq $mixedDir }).Count 'S14.8 整树活跃但有可删文件 → 进候选'
$mixedCand = @($mixedScan.candidates | Where-Object { $_.target -eq $mixedDir })
if ($mixedCand.Count -eq 1) {
    Assert-Equal 2 $mixedCand[0].stale_files 'S14.9 候选携带可删文件数'
    Assert-Equal 3000 $mixedCand[0].stale_bytes 'S14.10 候选携带可删字节'
}

$freshOnlyDir = Join-Path $root 'fresh-only'
[void](New-TestFile (Join-Path $freshOnlyDir 'new.bin') ('n' * 100) $recent)
$freshScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $freshOnlyDir -Mechanism 'file-sweep')) -Config $config -Now $now
Assert-Equal 0 @($freshScan.candidates | Where-Object { $_.target -eq $freshOnlyDir }).Count 'S14.11 全部未过门 → 不进候选'
$freshSkip = @($freshScan.skipped | Where-Object { $_.target -eq $freshOnlyDir })
Assert-Equal 1 $freshSkip.Count 'S14.12 无可删文件记为跳过'
if ($freshSkip.Count -eq 1) { Assert-Match ([string]$freshSkip[0].reason) '无可删文件' 'S14.13 跳过原因说明无可删文件' }

$emptyDir = Join-Path $root 'empty-files'
[void](New-Item -ItemType Directory -Path $emptyDir -Force)
$emptyScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $emptyDir -Mechanism 'file-sweep')) -Config $config -Now $now
$emptySkip = @($emptyScan.skipped | Where-Object { $_.target -eq $emptyDir })
Assert-Equal 1 $emptySkip.Count 'S14.14 空目录记为跳过'
if ($emptySkip.Count -eq 1) {
    Assert-Match ([string]$emptySkip[0].reason) '子树内无文件' 'S14.15 空目录与未过门文案互相区分'
}

Write-Host 'S15 文件数上限 file_cap'

$capFileDir = Join-Path $root 'file-cap-root'
for ($i = 1; $i -le 5; $i++) {
    [void](New-TestFile (Join-Path $capFileDir ("f$i.bin")) ('c' * 100) $old)
}
$fileCapConfig = @{
    AgeDays         = 14
    UnknownRoots    = @()
    ExtraPaths      = @()
    UnknownMinBytes = 1024
    ScanDepth       = 1
    SubtreeCap      = 5000
    FileCap         = 3
    SubtreeSeconds  = 20
}
$fileCapScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $capFileDir -Mechanism 'file-sweep')) -Config $fileCapConfig -Now $now
Assert-Equal 0 @($fileCapScan.candidates | Where-Object { $_.target -eq $capFileDir }).Count 'S15.1 触 file_cap 不进候选'
Assert-Equal 0 @($fileCapScan.inventory | Where-Object { $_.target -eq $capFileDir }).Count 'S15.2 触 file_cap 不进画像'
$fileCapSkip = @($fileCapScan.skipped | Where-Object { $_.target -eq $capFileDir })
Assert-Equal 1 $fileCapSkip.Count 'S15.3 触 file_cap 记跳过'
if ($fileCapSkip.Count -eq 1) {
    Assert-Match ([string]$fileCapSkip[0].reason) 'file_cap' 'S15.4 未判定原因含 file_cap'
}

$ageScanWithCap = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $capFileDir)) -Config $fileCapConfig -Now $now
Assert-Equal 1 @($ageScanWithCap.candidates | Where-Object { $_.target -eq $capFileDir }).Count 'S15.5 age-sweep 条目不受 file_cap 影响'

$noCapConfig = @{
    AgeDays         = 14
    UnknownRoots    = @()
    ExtraPaths      = @()
    UnknownMinBytes = 1024
    ScanDepth       = 1
    SubtreeCap      = 5000
    SubtreeSeconds  = 20
}
$noCapScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $capFileDir -Mechanism 'file-sweep')) -Config $noCapConfig -Now $now
Assert-Equal 1 @($noCapScan.candidates | Where-Object { $_.target -eq $capFileDir }).Count 'S15.6 未声明 file_cap 走兜底不触顶'

$capNameStat = Get-HostCleanSubtreeStat -Path $capFileDir -MaxEntries 2 -AgeDays 14 -Now $now -CapName 'file_cap'
Assert-True ([bool]$capNameStat.undetermined) 'S15.7 直接调用同受上限约束'
Assert-Match ([string]$capNameStat.reason) 'file_cap' 'S15.8 上限类型写进原因'

Write-Host 'S16 条目路径重叠去重'

$shapeRoot = New-TestRoot 'overlap'
$parentDir = Join-Path $shapeRoot 'parent'
$childDir = Join-Path $parentDir 'child'
[void](New-TestFile (Join-Path $parentDir 'parent-only.bin') ('p' * 100) $old)
[void](New-TestFile (Join-Path $childDir 'child-only.bin') ('c' * 200) $old)

$parentScan = Invoke-HostCleanScan -Platform 'windows' -Entries @(
    (New-Entry 'user' $parentDir -Mechanism 'file-sweep')
    (New-Entry 'user' $childDir -Mechanism 'file-sweep')
) -Config $config -Now $now
$parentInv = @($parentScan.inventory | Where-Object { $_.target -eq $parentDir })
$childInv = @($parentScan.inventory | Where-Object { $_.target -eq $childDir })
Assert-Equal 1 $childInv.Count 'S16.1 子条目保留完整范围'
if ($parentInv.Count -eq 1 -and $childInv.Count -eq 1) {
    Assert-Equal ([long]$childInv[0].bytes) ([long]$parentInv[0].excluded_bytes) 'S16.2 父条目 excluded_bytes 等于子条目字节'
    Assert-Equal 100 ([long]$parentInv[0].bytes) 'S16.3 父条目画像不含子条目字节'
    Assert-Equal 1 @($parentInv[0].excluded_paths).Count 'S16.4 父条目携带排除集'
    if (@($parentInv[0].excluded_paths).Count -eq 1) {
        Assert-Equal $childDir ([string]@($parentInv[0].excluded_paths)[0]) 'S16.5 排除集指向子条目路径'
    }
}

$siblingA = Join-Path $shapeRoot 'sibling-a'
$siblingB = Join-Path $shapeRoot 'sibling-b'
[void](New-TestFile (Join-Path $siblingA 'a.bin') ('a' * 100) $old)
[void](New-TestFile (Join-Path $siblingB 'b.bin') ('b' * 100) $old)
$siblingScan = Invoke-HostCleanScan -Platform 'windows' -Entries @(
    (New-Entry 'user' $siblingA)
    (New-Entry 'user' $siblingB)
) -Config $config -Now $now
$siblingInv = @($siblingScan.inventory | Where-Object { $_.target -eq $siblingA })
Assert-Equal 1 $siblingInv.Count 'S16.6 兄弟条目不互相排除'
if ($siblingInv.Count -eq 1) {
    Assert-Equal 0 ([long]$siblingInv[0].excluded_bytes) 'S16.7 兄弟条目 excluded_bytes 为 0'
    Assert-Equal 0 @($siblingInv[0].excluded_paths).Count 'S16.8 兄弟条目排除集为空'
}

$chainDir = Join-Path $shapeRoot 'chain'
$chainMid = Join-Path $chainDir 'mid'
$chainLeaf = Join-Path $chainMid 'leaf'
[void](New-TestFile (Join-Path $chainLeaf 'deep.bin') ('d' * 300) $old)
$chainScan = Invoke-HostCleanScan -Platform 'windows' -Entries @(
    (New-Entry 'user' $chainDir)
    (New-Entry 'user' $chainMid)
    (New-Entry 'user' $chainLeaf)
) -Config $config -Now $now
$chainTop = @($chainScan.inventory | Where-Object { $_.target -eq $chainDir })
$chainMidInv = @($chainScan.inventory | Where-Object { $_.target -eq $chainMid })
Assert-Equal 1 $chainTop.Count 'S16.9 顶层条目进画像'
if ($chainTop.Count -eq 1) {
    Assert-Equal 2 @($chainTop[0].excluded_paths).Count 'S16.10 顶层条目排除孙条目'
}
if ($chainMidInv.Count -eq 1) {
    Assert-Equal 1 @($chainMidInv[0].excluded_paths).Count 'S16.11 中间条目排除叶条目'
    Assert-Equal 0 ([long]$chainMidInv[0].bytes) 'S16.12 中间条目自身字节不含叶条目'
    Assert-Equal 300 ([long]$chainMidInv[0].excluded_bytes) 'S16.13 中间条目把叶条目字节计入排除'
}

Write-Host 'S20 存活探针（观测通道）'

# fixture：probeRoot 下四个顶层目录（目录名不出现在任何命中 token 中，
# 判定只取决于 marker 与命中路，不靠目录名巧合）：
#   orphan-tool  带 arkcli marker → orphan；copilot 进程路命中 → alive；
#   unknown-tool 无命中无 marker → undetermined；big-files 5000 文件 → undetermined。
# copilot 下另有 dead-vendor（含 marker），只在 ProbeDepth=2 时枚举到。
$probeRoot = New-TestRoot 'scan-probe'
$orphanToolDir = Join-Path $probeRoot 'orphan-tool'
[void](New-TestFile (Join-Path $orphanToolDir 'skills\.arkcli-managed-skills.json') '{}' $recent)
[void](New-TestFile (Join-Path $orphanToolDir 'data.bin') ('x' * 4096) $recent)
$liveDir = Join-Path $probeRoot 'copilot'
[void](New-Item -ItemType Directory -Path $liveDir -Force)
$vendorDir = Join-Path $liveDir 'dead-vendor'
[void](New-TestFile (Join-Path $vendorDir 'skills\.arkcli-managed-skills.json') '{}' $recent)
$unknownToolDir = Join-Path $probeRoot 'unknown-tool'
[void](New-Item -ItemType Directory -Path $unknownToolDir -Force)
$bigFilesDir = Join-Path $probeRoot 'big-files'
[void](New-Item -ItemType Directory -Path $bigFilesDir -Force)
for ($i = 0; $i -lt 5000; $i++) { [IO.File]::WriteAllText((Join-Path $bigFilesDir ("f$i.bin")), 'x') }

# 假采集器：八路全空，Overrides 只覆盖指定路。
function New-ProbeCollectors {
    param([hashtable]$Overrides = @{})
    $collectors = @{}
    foreach ($route in (Get-HostCleanProbeRouteNames)) {
        if ($Overrides.ContainsKey($route)) { $collectors[$route] = $Overrides[$route] }
        else { $collectors[$route] = { @() } }
    }
    return $collectors
}

function New-ScanProbeConfig {
    param([hashtable]$Overrides = @{})
    $cfg = @{
        AgeDays            = 14
        UnknownRoots       = @()
        ExtraPaths         = @()
        UnknownMinBytes    = 1024
        ScanDepth          = 1
        SubtreeCap         = 5000
        ProbeRoots         = @($probeRoot)
        ProbeDepth         = 1
        ProbeBudgetSeconds = 20
    }
    foreach ($key in $Overrides.Keys) { $cfg[$key] = $Overrides[$key] }
    return $cfg
}

# 计数采集器：每路命中一次自增一次，验证单轮采集只执行一轮（8 次）。
$script:probeCalls = @{ process = 0; path = 0; 'npm-global' = 0; 'registry-uninstall' = 0; 'install-dirs' = 0; 'user-assist' = 0; 'mui-cache' = 0; 'app-switched' = 0 }
$countingCollectors = @{
    'process'            = { $script:probeCalls['process']++; @('Copilot-Runtime') }
    'path'               = { $script:probeCalls['path']++; @('arkcli.ps1') }
    'npm-global'         = { $script:probeCalls['npm-global']++; @('@andops/cli') }
    'registry-uninstall' = { $script:probeCalls['registry-uninstall']++; @('SwitchHosts 4.2.0') }
    'install-dirs'       = { $script:probeCalls['install-dirs']++; @('Xmind') }
    'user-assist'        = { $script:probeCalls['user-assist']++; @('{6D809377}\Tencent\WeChat\WeChat.exe') }
    'mui-cache'          = { $script:probeCalls['mui-cache']++; @('C:\X\Quark.exe.FriendlyAppName') }
    'app-switched'       = { $script:probeCalls['app-switched']++; @('WorkBuddy.WorkBuddy') }
}
$probeScan = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config (New-ScanProbeConfig) -Now $now -ProbeCollectors $countingCollectors

Assert-Equal 4 @($probeScan.orphans).Count 'S20.1 depth=1 全量条目等于容器直接子目录数'
$probePaths = @($orphanToolDir, $liveDir, $unknownToolDir, $bigFilesDir)
$leaked = @($probeScan.candidates | Where-Object { $probePaths -contains [string]$_.target })
Assert-Equal 0 $leaked.Count 'S20.2 探针路径不进清理候选'
Assert-Equal 0 @($probeScan.skipped).Count 'S20.3 探针不写跳过'
Assert-Equal 0 @($probeScan.unknown).Count 'S20.4 探针不写未知发现'

$orphanEntry = @($probeScan.orphans | Where-Object { $_.path -eq $orphanToolDir })
$aliveEntry = @($probeScan.orphans | Where-Object { $_.path -eq $liveDir })
$unknownEntry = @($probeScan.orphans | Where-Object { $_.path -eq $unknownToolDir })
$bigEntry = @($probeScan.orphans | Where-Object { $_.path -eq $bigFilesDir })
Assert-Equal 1 $orphanEntry.Count 'S20.5 orphan 条目在位'
Assert-Equal 1 $aliveEntry.Count 'S20.6 alive 条目在位'
Assert-Equal 1 $unknownEntry.Count 'S20.7 无命中无 marker 条目在位'
Assert-Equal 1 $bigEntry.Count 'S20.8 大文件目录条目在位'
if ($orphanEntry.Count -eq 1) {
    Assert-Equal 'orphan' $orphanEntry[0].verdict 'S20.9 八路全空且命中 marker 判 orphan'
    Assert-True (@($orphanEntry[0].markers) -match 'arkcli').Count -ge 1 'S20.10 orphan 附 marker 出处'
    Assert-True ([long]$orphanEntry[0].bytes -gt 0) 'S20.11 orphan 体积已结算且大于 0'
    Assert-True ([bool]$orphanEntry[0].bytes_settled) 'S20.12 orphan 体积结算标记为真'
    Assert-Equal 1 $orphanEntry[0].depth 'S20.13 顶层目录 depth 为 1'
}
if ($aliveEntry.Count -eq 1) {
    Assert-Equal 'alive' $aliveEntry[0].verdict 'S20.14 进程路命中判 alive'
    Assert-True (@($aliveEntry[0].hit_routes) -contains 'process') 'S20.15 alive 附命中路由'
    Assert-True ($null -eq $aliveEntry[0].bytes) 'S20.16 非 orphan 体积保持未结算'
    Assert-False ([bool]$aliveEntry[0].bytes_settled) 'S20.17 alive 结算标记为假'
}
if ($unknownEntry.Count -eq 1) {
    Assert-Equal 'undetermined' $unknownEntry[0].verdict 'S20.18 无命中无 marker 停留 undetermined'
    Assert-True ($null -eq $unknownEntry[0].bytes) 'S20.19 undetermined 体积保持未结算'
}
if ($bigEntry.Count -eq 1) {
    Assert-Equal 'undetermined' $bigEntry[0].verdict 'S20.20 5000 文件不改变判定结果'
}

$probeSummary = $probeScan.probe
Assert-Equal 8 $probeSummary.routes_total 'S20.21 probe 摘要 routes_total 为 8'
Assert-Equal 8 $probeSummary.routes_ok 'S20.22 probe 摘要 routes_ok 为 8'
Assert-Equal 0 $probeSummary.routes_failed 'S20.23 probe 摘要 routes_failed 为 0'
Assert-Equal 1 @($probeSummary.roots).Count 'S20.24 probe 摘要记录扫描根'
Assert-Equal $probeRoot ([string]@($probeSummary.roots)[0]) 'S20.25 扫描根为展开后的探针根'
Assert-Equal 1 $probeSummary.depth 'S20.26 probe 摘要 depth 为 1'
Assert-Equal 20 $probeSummary.budget_seconds 'S20.27 probe 摘要预算为声明值'
Assert-False ([bool]$probeSummary.budget_exhausted) 'S20.28 预算未耗尽'
Assert-Equal 4 $probeSummary.scanned 'S20.29 probe 摘要扫描数等于直接子目录数'
Assert-Equal 1 $probeSummary.alive 'S20.30 probe 摘要 alive 计数'
Assert-Equal 1 $probeSummary.orphan 'S20.31 probe 摘要 orphan 计数'
Assert-Equal 2 $probeSummary.undetermined 'S20.32 probe 摘要 undetermined 计数'
Assert-True ($probeSummary.elapsed_ms -ge 0) 'S20.33 probe 摘要记录耗时'
Assert-Equal 1 $probeScan.totals.probe_orphans 'S20.34 totals 记 probe_orphans'
Assert-Equal 8 (($script:probeCalls.Values | Measure-Object -Sum).Sum) 'S20.35 八路采集单轮各执行一次（4 个目录仍只 8 次调用）'

$depth2Scan = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config (New-ScanProbeConfig @{ ProbeDepth = 2 }) -Now $now -ProbeCollectors (New-ProbeCollectors @{ 'process' = { @('Copilot-Runtime') } })
$vendorEntry = @($depth2Scan.orphans | Where-Object { $_.path -eq $vendorDir })
Assert-Equal 1 $vendorEntry.Count 'S20.36 depth=2 枚举出两层目录'
if ($vendorEntry.Count -eq 1) {
    Assert-Equal 2 $vendorEntry[0].depth 'S20.37 两层条目 depth 为 2'
    Assert-Equal 'orphan' $vendorEntry[0].verdict 'S20.38 两层 marker 目录判 orphan'
}
$liveD2 = @($depth2Scan.orphans | Where-Object { $_.path -eq $liveDir })
if ($liveD2.Count -eq 1) {
    Assert-Equal 'alive' $liveD2[0].verdict 'S20.39 命中路的父目录不因子目录 marker 翻转'
}
Assert-Equal 6 $depth2Scan.probe.scanned 'S20.40 depth=2 扫描数为两层目录并集'

$declaredProbeScan = Invoke-HostCleanScan -Platform 'windows' -Entries @((New-Entry 'user' $orphanToolDir)) -Config (New-ScanProbeConfig) -Now $now -ProbeCollectors (New-ProbeCollectors)
$declaredOrphan = @($declaredProbeScan.orphans | Where-Object { $_.path -eq $orphanToolDir })
Assert-Equal 1 $declaredOrphan.Count 'S20.41 声明标注扫描含 orphan 条目'
if ($declaredOrphan.Count -eq 1) {
    Assert-True ([bool]$declaredOrphan[0].declared) 'S20.42 catalog 内目标下的壳目录 declared=true'
    Assert-Equal 'orphan' $declaredOrphan[0].verdict 'S20.43 declared 标注不改变 orphan 结论'
}

$zeroBudgetScan = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config (New-ScanProbeConfig @{ ProbeBudgetSeconds = 0 }) -Now $now -ProbeCollectors (New-ProbeCollectors)
$zeroEntry = @($zeroBudgetScan.orphans | Where-Object { $_.path -eq $orphanToolDir })
Assert-Equal 1 $zeroEntry.Count 'S20.44 预算 0 扫描含 orphan 条目'
if ($zeroEntry.Count -eq 1) {
    Assert-False ([bool]$zeroEntry[0].bytes_settled) 'S20.45 预算 0 时孤儿体积不结算'
    Assert-True ($null -eq $zeroEntry[0].bytes) 'S20.46 预算 0 时 bytes 为空'
    Assert-Match ([string]$zeroEntry[0].bytes_reason) '预算' 'S20.47 预算 0 附未结算原因'
}
Assert-True ([bool]$zeroBudgetScan.probe.budget_exhausted) 'S20.48 预算 0 标记 budget_exhausted'
Assert-Equal 4 $zeroBudgetScan.probe.scanned 'S20.49 预算 0 不中止整轮扫描'

# 预算 1 秒：120 个孤儿壳目录，robocopy 进程启动开销保证超出预算，
# 首个先结算、其后超额项带未结算标记，整轮不中止。
$budgetRoot = New-TestRoot 'scan-probe-budget'
for ($i = 1; $i -le 120; $i++) {
    $shellDir = Join-Path $budgetRoot ('shell-' + $i.ToString('000'))
    [void](New-TestFile (Join-Path $shellDir 'skills\.arkcli-managed-skills.json') '{}')
    [void](New-TestFile (Join-Path $shellDir 'data.bin') ('d' * 200))
}
$budgetScan = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config (New-ScanProbeConfig @{ ProbeRoots = @($budgetRoot); ProbeBudgetSeconds = 1 }) -Now $now -ProbeCollectors (New-ProbeCollectors)
Assert-Equal 120 $budgetScan.probe.scanned 'S20.50 预算耗尽不中止整轮扫描'
Assert-Equal 120 $budgetScan.probe.orphan 'S20.51 预算耗尽不影响判定计数'
$settledCount = @($budgetScan.orphans | Where-Object { [bool]$_.bytes_settled }).Count
$unsettledCount = @($budgetScan.orphans | Where-Object { ([string]$_.bytes_reason) -match '预算' }).Count
Assert-True ($settledCount -ge 1) 'S20.52 预算内的孤儿先到先结算'
Assert-True ($unsettledCount -ge 1) 'S20.53 预算耗尽后超额孤儿带未结算标记'
Assert-True ([bool]$budgetScan.probe.budget_exhausted) 'S20.54 预算耗尽标记为真'
Assert-Equal 120 ($settledCount + $unsettledCount) 'S20.55 结算态二分完备（已结算 ∪ 未结算 = 全体孤儿）'

$failScan = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config (New-ScanProbeConfig) -Now $now -ProbeCollectors (New-ProbeCollectors @{ 'process' = { throw '进程表权限不足' } })
$failEntry = @($failScan.orphans | Where-Object { $_.path -eq $orphanToolDir })
Assert-Equal 1 $failEntry.Count 'S20.56 失败扫描含该条目'
if ($failEntry.Count -eq 1) {
    Assert-Equal 'undetermined' $failEntry[0].verdict 'S20.57 采集路抛错时孤儿降级 undetermined'
    Assert-True (@($failEntry[0].failed_routes) -contains 'process') 'S20.58 失败路由随条目记账'
    Assert-Equal 0 @($failEntry[0].hit_routes).Count 'S20.59 降级条目无命中路由'
}
Assert-Equal 1 $failScan.probe.routes_failed 'S20.60 probe 摘要失败路数为 1'
Assert-True (@($failScan.probe.failed_routes) -contains 'process') 'S20.61 probe 摘要失败路由清单'
Assert-Equal 7 $failScan.probe.routes_ok 'S20.62 probe 摘要 ok 路数为 7'
Assert-Equal 0 $failScan.probe.alive 'S20.63 失败轮无 alive 计数'
Assert-Equal 0 $failScan.totals.probe_orphans 'S20.64 降级轮不产生孤儿计数'

$capProbeRoot = New-TestRoot 'scan-probe-cap'
foreach ($n in @('cap-a', 'cap-b', 'cap-c')) {
    [void](New-Item -ItemType Directory -Path (Join-Path $capProbeRoot $n) -Force)
}
[void](New-TestFile (Join-Path $capProbeRoot 'cap-a\skills\.arkcli-managed-skills.json') '{}')
$capProbeScan = Invoke-HostCleanScan -Platform 'windows' -Entries @() -Config (New-ScanProbeConfig @{ ProbeRoots = @($capProbeRoot); SubtreeCap = 2 }) -Now $now -ProbeCollectors (New-ProbeCollectors)
$overCapEntries = @($capProbeScan.orphans | Where-Object { ([string]$_.reason) -match '超上限' })
Assert-Equal 1 $overCapEntries.Count 'S20.65 枚举超上限的目录被保留并标记'
if ($overCapEntries.Count -eq 1) {
    Assert-Equal 'undetermined' $overCapEntries[0].verdict 'S20.66 超上限目录保留为 undetermined（与 unknown 超限即丢弃相反）'
    Assert-Equal 0 @($overCapEntries[0].failed_routes).Count 'S20.67 超上限不是探针失败'
}
$capAEntry = @($capProbeScan.orphans | Where-Object { $_.path -eq (Join-Path $capProbeRoot 'cap-a') })
Assert-Equal 1 $capAEntry.Count 'S20.68 上限内条目在位'
if ($capAEntry.Count -eq 1) {
    Assert-Equal 'orphan' $capAEntry[0].verdict 'S20.69 上限内的目录照常判定'
}
Assert-Equal 3 $capProbeScan.probe.scanned 'S20.70 超上限目录计入扫描数'

Complete-Tests -Suite 'scan'
