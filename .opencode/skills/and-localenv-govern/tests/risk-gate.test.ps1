# ================================================================
# @component: and-localenv-govern/tests/risk-gate
# @desc:      风险档与提权门——high 默认只建议、声明显式开启后执行、
#              无提权降级为只报告、系统域 age-sweep 被拒、
#              official-cmd / special 按声明执行（以桩命令 / 桩执行器替代）。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $skillRoot 'scripts/lib/catalog.ps1')
. (Join-Path $skillRoot 'scripts/lib/clean.ps1')

$now = [datetime]'2026-10-31T12:00:00'
$old = $now.AddDays(-60)

function New-Cand {
    param([string]$Target, [long]$Bytes = 1000, [string]$Domain = 'user', [string]$Mechanism = 'age-sweep', [string]$Param = '-', [string]$Risk = 'medium', [string]$Elevated = 'no')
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
    }
}

function New-OldDir {
    param([string]$Parent, [string]$Name)
    $path = Join-Path $Parent $Name
    [void](New-TestFile (Join-Path $path 'a.bin') ('a' * 1000) $old)
    return $path
}

$root = New-TestRoot 'risk-gate'
$config = @{ AgeDays = 14; DenyList = @(); SubtreeCap = 1000 }

Write-Host 'R1 high 默认只建议'

$highDefault = New-OldDir $root 'high-default'
$res = Invoke-HostCleanClean -Candidates @((New-Cand $highDefault 1000 -Risk 'high')) -Boundary @($highDefault) `
    -Config $config -Now $now -Profile 'apply' -Elevated $false
Assert-True (Test-Path -LiteralPath $highDefault) 'R1.1 high 默认不删除'
Assert-Equal 'skipped' (@($res.actions)[0]).status 'R1.2 high 默认记为跳过'
Assert-Match ([string](@($res.actions)[0]).reason) '建议' 'R1.3 high 默认原因指向只建议'

Write-Host 'R2 声明显式开启 high 后执行'

$highOn = New-OldDir $root 'high-on'
$res = Invoke-HostCleanClean -Candidates @((New-Cand $highOn 1000 -Risk 'high')) -Boundary @($highOn) `
    -Config $config -Now $now -Profile 'apply' -Elevated $false -HighRisk $true
Assert-False (Test-Path -LiteralPath $highOn) 'R2.1 开启 high_risk 后执行删除'

Write-Host 'R3 无提权降级为只报告'

$elevatedDefault = New-OldDir $root 'elevated-default'
$res = Invoke-HostCleanClean -Candidates @((New-Cand $elevatedDefault 1000 -Elevated 'yes')) -Boundary @($elevatedDefault) `
    -Config $config -Now $now -Profile 'apply' -Elevated $false
Assert-True (Test-Path -LiteralPath $elevatedDefault) 'R3.1 无提权不删除需提权条目'
Assert-Match ([string](@($res.actions)[0]).reason) '提权|管理员' 'R3.2 降级原因指向提权'

Write-Host 'R4 有提权则执行'

$elevatedOn = New-OldDir $root 'elevated-on'
$res = Invoke-HostCleanClean -Candidates @((New-Cand $elevatedOn 1000 -Elevated 'yes')) -Boundary @($elevatedOn) `
    -Config $config -Now $now -Profile 'apply' -Elevated $true
Assert-False (Test-Path -LiteralPath $elevatedOn) 'R4.1 有提权时执行需提权条目'

Write-Host 'R5 系统域 age-sweep 被拒'

$systemRow = @('system', '%WINDIR%\Temp', 'age-sweep', '-', 'medium', 'machine', 'yes', '系统域禁裸删')
$rowCheck = Test-HostCleanCatalogRow -Kind 'clean' -Fields $systemRow -LineNumber 9
Assert-False $rowCheck.ok 'R5.1 catalog 层拒绝系统域 age-sweep'
Assert-Match ([string]$rowCheck.reason) '系统域' 'R5.2 拒绝原因指向系统域'

$systemTarget = New-OldDir $root 'system-bare'
$res = Invoke-HostCleanClean -Candidates @((New-Cand $systemTarget 1000 -Domain 'system' -Elevated 'yes')) `
    -Boundary @($systemTarget) -Config $config -Now $now -Profile 'apply' -Elevated $true
Assert-True (Test-Path -LiteralPath $systemTarget) 'R5.3 执行层同样拒绝系统域裸删'
Assert-Match ([string](@($res.actions)[0]).reason) '系统域' 'R5.4 执行层拒绝原因指向系统域'

Write-Host 'R6 official-cmd 按声明执行（桩命令）'

$cmdTarget = New-OldDir $root 'official-cmd'
$recorded = New-Object System.Collections.ArrayList
$runner = {
    param($Command)
    [void]$recorded.Add([string]$Command)
    return 0
}
$res = Invoke-HostCleanClean -Candidates @((New-Cand $cmdTarget 1000 -Domain 'pkg' -Mechanism 'official-cmd' -Param 'stub-clean --force')) `
    -Boundary @($cmdTarget) -Config $config -Now $now -Profile 'apply' -Elevated $false -CommandRunner $runner
Assert-Equal 1 $recorded.Count 'R6.1 官方命令被执行一次'
Assert-Equal 'stub-clean --force' ([string]$recorded[0]) 'R6.2 命令原文来自声明参数列'
Assert-Equal 'deleted' (@($res.actions)[0]).status 'R6.3 官方命令成功记为删除'

$failingRunner = { param($Command) return 2 }
$res = Invoke-HostCleanClean -Candidates @((New-Cand $cmdTarget 1000 -Domain 'pkg' -Mechanism 'official-cmd' -Param 'stub-clean --bad')) `
    -Boundary @($cmdTarget) -Config $config -Now $now -Profile 'apply' -Elevated $false -CommandRunner $failingRunner
Assert-Equal 'failed' (@($res.actions)[0]).status 'R6.4 官方命令非零退出记为失败'

Write-Host 'R7 special 按声明执行（桩执行器）'

$specialIds = New-Object System.Collections.ArrayList
$specialRunner = {
    param($Id, $Target)
    [void]$specialIds.Add([string]$Id)
    return [pscustomobject]@{ ok = $true; reason = ''; reclaimed_bytes = [long]123 }
}
$res = Invoke-HostCleanClean -Candidates @((New-Cand '-' 0 -Domain 'special' -Mechanism 'special' -Param 'recycle-bin')) `
    -Boundary @('-') -Config $config -Now $now -Profile 'apply' -Elevated $false -SpecialRunner $specialRunner
Assert-Equal 1 $specialIds.Count 'R7.1 特殊机制执行器被调用'
Assert-Equal 'recycle-bin' ([string]$specialIds[0]) 'R7.2 专有标识来自声明参数列'
Assert-Equal 'deleted' (@($res.actions)[0]).status 'R7.3 特殊机制成功记为删除'
Assert-Equal 123 $res.totals.reclaimed_bytes 'R7.4 特殊机制回收量按执行器回报'

$specialSkipped = { param($Id, $Target) return [pscustomobject]@{ ok = $false; reason = '需要交互式磁盘清理'; reclaimed_bytes = [long]0 } }
$res = Invoke-HostCleanClean -Candidates @((New-Cand '-' 0 -Domain 'special' -Mechanism 'special' -Param 'windows-old')) `
    -Boundary @('-') -Config $config -Now $now -Profile 'apply' -Elevated $false -SpecialRunner $specialSkipped
Assert-Equal 'skipped' (@($res.actions)[0]).status 'R7.5 特殊机制声明只报告时记为跳过'
Assert-Match ([string](@($res.actions)[0]).reason) '交互' 'R7.6 跳过原因来自执行器'

$specialFailed = { param($Id, $Target) return [pscustomobject]@{ ok = $false; status = 'failed'; reason = '回收站清理失败：路径不可用'; reclaimed_bytes = [long]0 } }
$res = Invoke-HostCleanClean -Candidates @((New-Cand '-' 0 -Domain 'special' -Mechanism 'special' -Param 'recycle-bin')) `
    -Boundary @('-') -Config $config -Now $now -Profile 'apply' -Elevated $false -SpecialRunner $specialFailed
Assert-Equal 'failed' (@($res.actions)[0]).status 'R7.7 特殊机制执行失败记为失败（不混记跳过）'
Assert-Match ([string](@($res.actions)[0]).reason) '失败' 'R7.8 失败原因来自执行器'

$specialBare = { param($Id, $Target) return [pscustomobject]@{ ok = $false; reason = '未标注状态'; reclaimed_bytes = [long]0 } }
$res = Invoke-HostCleanClean -Candidates @((New-Cand '-' 0 -Domain 'special' -Mechanism 'special' -Param 'recycle-bin')) `
    -Boundary @('-') -Config $config -Now $now -Profile 'apply' -Elevated $false -SpecialRunner $specialBare
Assert-Equal 'skipped' (@($res.actions)[0]).status 'R7.9 执行器未标状态时保持跳过语义'

Write-Host 'R8 系统域 file-sweep 双拒'

$fileSweepSystemRow = @('system', '%WINDIR%\Temp', 'file-sweep', '-', 'medium', 'machine', 'yes', '系统域禁文件粒度裸删')
$fileSweepRowCheck = Test-HostCleanCatalogRow -Kind 'clean' -Fields $fileSweepSystemRow -LineNumber 10
Assert-False $fileSweepRowCheck.ok 'R8.1 catalog 层拒绝系统域 file-sweep'
Assert-Match ([string]$fileSweepRowCheck.reason) '系统域' 'R8.2 拒收原因指向系统域'

$fileSweepUserRow = @('user', '%TEMP%', 'file-sweep', '-', 'medium', 'user', 'no', '用户域文件粒度清理')
$fileSweepUserCheck = Test-HostCleanCatalogRow -Kind 'clean' -Fields $fileSweepUserRow -LineNumber 11
Assert-True $fileSweepUserCheck.ok 'R8.3 用户域 file-sweep 可声明'

$virtualRow = @('user', '-', 'file-sweep', '-', 'medium', 'user', 'no', '缺真实路径')
$virtualCheck = Test-HostCleanCatalogRow -Kind 'clean' -Fields $virtualRow -LineNumber 12
Assert-False $virtualCheck.ok 'R8.4 file-sweep 需要真实目录路径'
Assert-Match ([string]$virtualCheck.reason) '目录路径' 'R8.5 拒收原因指向路径要求'

$systemSweepTarget = New-OldDir $root 'system-file-sweep'
$res = Invoke-HostCleanClean -Candidates @((New-Cand $systemSweepTarget 1000 -Domain 'system' -Mechanism 'file-sweep' -Elevated 'yes')) `
    -Boundary @($systemSweepTarget) -Config $config -Now $now -Profile 'apply' -Elevated $true
Assert-True (Test-Path -LiteralPath $systemSweepTarget) 'R8.6 执行层拒绝系统域 file-sweep'
Assert-Equal 'skipped' (@($res.actions)[0]).status 'R8.7 系统域 file-sweep 记为跳过'
Assert-Match ([string](@($res.actions)[0]).reason) '系统域' 'R8.8 跳过原因指向系统域'

Complete-Tests -Suite 'risk-gate'
