# ================================================================
# @component: and-localenv-govern/tests/migrate
# @desc:      迁移执行（migrate）契约——预检三条件、三机制成功路径、
#              对账失败回滚、系统目录禁区、deny-list 地板、风险档 / 提权门、
#              report-only 零搬移、动作门与状态计数。测试夹具使用真实文件操作，
#              仅对外部工具入口（配置命令 / 厂商搬移）注入桩。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $skillRoot 'scripts/lib/catalog.ps1')
. (Join-Path $skillRoot 'scripts/lib/scan.ps1')

$migrateLib = Join-Path $skillRoot 'scripts/lib/migrate.ps1'
$libExists = Test-Path -LiteralPath $migrateLib
Assert-True $libExists 'M0.1 迁移执行器存在'
if ($libExists) {
    . $migrateLib
} else {
    # 红阶段占位：让后续断言逐条失败，而不是脚本加载即中断。
    function Invoke-HostMigrate {
        param($Candidates, $Config, $Now, $Action, $Profile, $Elevated, $HighRisk, $DenyList, $SpaceProbe, $ConfigRunner, $RelocateRunner, $Verifier)
        return [pscustomobject]@{
            actions = @()
            totals  = [ordered]@{ migrated = 0; retained = 0; skipped = 0; rolled_back = 0; failed = 0 }
        }
    }
}

$now = [datetime]'2026-10-31T12:00:00'

function New-TestDir {
    param([string]$Parent, [string]$Name, [int]$Bytes = 2048)
    $path = Join-Path $Parent $Name
    [void](New-TestFile (Join-Path $path 'payload.bin') ('m' * $Bytes) $now.AddDays(-1))
    return $path
}

function New-MigrateCand {
    param(
        [string]$Source,
        [string]$Destination,
        [string]$Mechanism = 'move-link',
        [string]$Param = '-',
        [string]$Verify = 'bytes+path',
        [string]$Rollback = 'move-back',
        [string]$Risk = 'medium',
        [string]$Scope = 'user',
        [string]$Elevated = 'no'
    )
    return [pscustomobject]@{
        domain      = 'user'
        scope       = $Scope
        target      = $Source
        source      = $Source
        mechanism   = $Mechanism
        param       = $Param
        destination = $Destination
        verify      = $Verify
        rollback    = $Rollback
        risk        = $Risk
        elevated    = $Elevated
        bytes       = [long]0
    }
}

Write-Host 'M1 预检三条件'

$root = New-TestRoot 'migrate'

$spaceSource = New-TestDir $root 'space-source' 4096
$spaceDest = Join-Path $root 'space-dest'
$spaceRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $spaceSource $spaceDest)) `
    -Config @{} -Now $now -Profile 'apply' -SpaceProbe { param($rootPath) return [long]100 }
$spaceAction = @($spaceRes.actions)[0]
Assert-Equal 'retained' $spaceAction.status 'M1.1 空间不足只报告（retained）'
Assert-Match ([string]$spaceAction.reason) '空间' 'M1.2 空间不足原因可读'
Assert-False ([bool]$spaceAction.precheck.space_ok) 'M1.3 预检空间结论为不通过'
Assert-Equal 100 ([long]$spaceAction.precheck.space_available_bytes) 'M1.4 预检记录可用空间'
Assert-Equal 4506 ([long]$spaceAction.precheck.space_required_bytes) 'M1.5 预检记录需求空间（源 × 1.1 向上取整）'
Assert-True (Test-Path -LiteralPath (Join-Path $spaceSource 'payload.bin')) 'M1.6 空间不足未搬移'

$nestSource = New-TestDir $root 'nest-source' 1024
$nestDest = Join-Path $nestSource 'inner-dest'
$nestRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $nestSource $nestDest)) -Config @{} -Now $now -Profile 'apply'
$nestAction = @($nestRes.actions)[0]
Assert-Equal 'skipped' $nestAction.status 'M1.7 目标在源子树内被拒收（skipped）'
Assert-Match ([string]$nestAction.reason) '子树' 'M1.8 拒收原因指向源子树'
Assert-True (Test-Path -LiteralPath (Join-Path $nestSource 'payload.bin')) 'M1.9 源子树内目标未搬移'

$busySource = New-TestDir $root 'busy-source' 1024
$busyDest = Join-Path $root 'busy-dest'
$busyFile = Join-Path $busySource 'payload.bin'
$busyHandle = [IO.File]::Open($busyFile, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::None)
try {
    $busyRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $busySource $busyDest)) -Config @{} -Now $now -Profile 'apply'
} finally {
    $busyHandle.Dispose()
}
$busyAction = @($busyRes.actions)[0]
Assert-Equal 'retained' $busyAction.status 'M1.10 源被占用只报告（retained）'
Assert-Match ([string]$busyAction.reason) '占用' 'M1.11 源被占用原因可读'
Assert-True (Test-Path -LiteralPath $busyFile) 'M1.12 源被占用未搬移'

Write-Host 'M2 三机制成功路径'

$configSource = New-TestDir $root 'config-source' 2048
$configDest = Join-Path $root 'config-dest'
$configLog = Join-Path $root 'config.log'
$configRunner = {
    param($Entry, $Destination)
    Set-Content -LiteralPath $configLog -Value ([string]$Entry.mechanism + '->' + $Destination) -Encoding UTF8
    return $true
}.GetNewClosure()
$configRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $configSource $configDest -Mechanism 'config-redirect' -Param 'sample.cache-dir' -Verify 'bytes+config' -Rollback 'restore-config')) `
    -Config @{} -Now $now -Profile 'apply' -ConfigRunner $configRunner
$configAction = @($configRes.actions)[0]
Assert-Equal 'migrated' $configAction.status 'M2.1 config-redirect 迁移成功'
Assert-True (Test-Path -LiteralPath (Join-Path $configDest 'payload.bin')) 'M2.2 config-redirect 数据搬到目标'
Assert-False (Test-Path -LiteralPath $configSource) 'M2.3 config-redirect 原位置不建实体目录或链接'
$configText = ''
if (Test-Path -LiteralPath $configLog) { $configText = [string](Get-Content -LiteralPath $configLog -Raw -Encoding UTF8) }
Assert-Match $configText ([regex]::Escape($configDest)) 'M2.4 配置命令收到目标路径'
Assert-Equal 1 $configRes.totals.migrated 'M2.5 迁移计数为 1'

$linkSource = New-TestDir $root 'link-source' 3072
$linkDest = Join-Path $root 'link-dest'
$linkRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $linkSource $linkDest -Mechanism 'move-link')) -Config @{} -Now $now -Profile 'apply'
$linkAction = @($linkRes.actions)[0]
Assert-Equal 'migrated' $linkAction.status 'M2.6 move-link 迁移成功'
Assert-True (Test-Path -LiteralPath (Join-Path $linkDest 'payload.bin')) 'M2.7 move-link 数据搬到目标'
$linkItem = Get-Item -LiteralPath $linkSource -Force -ErrorAction SilentlyContinue
Assert-True ($null -ne $linkItem -and [string]$linkItem.LinkType -eq 'Junction') 'M2.8 原路径为目录联接'
Assert-True (Test-Path -LiteralPath (Join-Path $linkSource 'payload.bin')) 'M2.9 联接可解析到目标内容'

$relocateSource = New-TestDir $root 'relocate-source' 1536
$relocateDest = Join-Path $root 'relocate-dest'
$relocateLog = Join-Path $root 'relocate.log'
$relocateRunner = {
    param($Entry, $Destination)
    [void](New-Item -ItemType Directory -Path (Split-Path -Parent $Destination) -Force)
    [IO.Directory]::Move([string]$Entry.source, $Destination)
    Set-Content -LiteralPath $relocateLog -Value ('relocated->' + $Destination) -Encoding UTF8
    return $true
}.GetNewClosure()
$relocateRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $relocateSource $relocateDest -Mechanism 'official-relocate' -Verify 'bytes+path' -Rollback 'move-back')) `
    -Config @{} -Now $now -Profile 'apply' -RelocateRunner $relocateRunner
$relocateAction = @($relocateRes.actions)[0]
Assert-Equal 'migrated' $relocateAction.status 'M2.10 official-relocate 迁移成功'
Assert-True (Test-Path -LiteralPath (Join-Path $relocateDest 'payload.bin')) 'M2.11 official-relocate 数据搬到目标'
Assert-FileExists $relocateLog 'M2.12 厂商搬移入口被调用'

Write-Host 'M3 对账失败回滚'

$rollbackSource = New-TestDir $root 'rollback-source' 1024
$rollbackDest = Join-Path $root 'rollback-dest'
$badVerifier = { param($Entry, $Source, $Destination, $ExpectedBytes) return @{ ok = $false; reason = '人为破坏：字节不一致' } }
$rollbackRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $rollbackSource $rollbackDest -Mechanism 'move-link' -Rollback 'move-back')) `
    -Config @{} -Now $now -Profile 'apply' -Verifier $badVerifier
$rollbackAction = @($rollbackRes.actions)[0]
Assert-Equal 'rolled_back' $rollbackAction.status 'M3.1 对账失败记为已回滚'
Assert-Match ([string]$rollbackAction.reason) '已回滚' 'M3.2 回滚原因可读'
Assert-True (Test-Path -LiteralPath (Join-Path $rollbackSource 'payload.bin')) 'M3.3 回滚后原路径恢复实体数据'
$rollbackItem = Get-Item -LiteralPath $rollbackSource -Force -ErrorAction SilentlyContinue
Assert-True ($null -ne $rollbackItem -and [string]$rollbackItem.LinkType -ne 'Junction') 'M3.4 回滚后原路径不是联接'
Assert-False (Test-Path -LiteralPath (Join-Path $rollbackDest 'payload.bin')) 'M3.5 回滚后目标不留数据'
Assert-Equal 1 $rollbackRes.totals.rolled_back 'M3.6 回滚计数为 1'

Write-Host 'M4 系统目录禁区'

$systemRes = Invoke-HostMigrate -Candidates @((New-MigrateCand 'C:\Windows\System32\host-govern-test' (Join-Path $root 'sys-dest') -Mechanism 'move-link')) `
    -Config @{} -Now $now -Profile 'apply'
$systemAction = @($systemRes.actions)[0]
Assert-Equal 'skipped' $systemAction.status 'M4.1 系统目录条目被拒收'
Assert-Match ([string]$systemAction.reason) '系统目录' 'M4.2 拒收原因指向系统目录'
Assert-False (Test-Path -LiteralPath (Join-Path $root 'sys-dest')) 'M4.3 系统目录未产生搬移'

Write-Host 'M5 report-only 零搬移'

$roSource = New-TestDir $root 'ro-source' 1024
$roDest = Join-Path $root 'ro-dest'
$roRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $roSource $roDest)) -Config @{} -Now $now -Profile 'report-only'
$roAction = @($roRes.actions)[0]
Assert-Equal 'retained' $roAction.status 'M5.1 report-only 记为保留'
Assert-Match ([string]$roAction.reason) 'report-only' 'M5.2 report-only 原因可读'
Assert-True (Test-Path -LiteralPath (Join-Path $roSource 'payload.bin')) 'M5.3 report-only 源未搬移'
Assert-False (Test-Path -LiteralPath $roDest) 'M5.4 report-only 不创建目标'

# 只读档不执行动作，三道执行门不应挡掉预检结论（与 clean 侧「只读档不执行」同义）。
$roHighSource = New-TestDir $root 'ro-high-source' 1024
$roHighDest = Join-Path $root 'ro-high-dest'
$roHighRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $roHighSource $roHighDest -Risk 'high')) -Config @{} -Now $now -Profile 'report-only'
$roHighAction = @($roHighRes.actions)[0]
Assert-Equal 'retained' $roHighAction.status 'M5.5 report-only 下高风险条目仍记只读档保留'
Assert-True ($null -ne $roHighAction.precheck.space_ok) 'M5.6 report-only 下高风险条目仍给预检结论'

Write-Host 'M6 动作门'

$gateSource = New-TestDir $root 'gate-source' 1024
$gateDest = Join-Path $root 'gate-dest'
$gateRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $gateSource $gateDest)) -Config @{} -Now $now -Profile 'apply' -Action 'clean'
$gateAction = @($gateRes.actions)[0]
Assert-Equal 'skipped' $gateAction.status 'M6.1 非 migrate 动作被拦截'
Assert-Match ([string]$gateAction.reason) '动作' 'M6.2 动作门原因可读'
Assert-True (Test-Path -LiteralPath (Join-Path $gateSource 'payload.bin')) 'M6.3 动作门后源未搬移'
Assert-Equal 0 $gateRes.totals.migrated 'M6.4 动作门后迁移计数为 0'

Write-Host 'M7 deny-list 地板'

$denyRoot = Join-Path $root 'deny-root'
$denyParent = New-TestDir $denyRoot 'parent' 1024
$denyChild = New-TestDir $denyParent 'child' 1024
$denyDest = Join-Path $root 'deny-dest'
$denyRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $denyChild $denyDest)) -Config @{} -Now $now -Profile 'apply' -DenyList @($denyParent)
$denyAction = @($denyRes.actions)[0]
Assert-Equal 'skipped' $denyAction.status 'M7.1 deny-list 命中强制跳过'
Assert-Match ([string]$denyAction.reason) 'deny-list' 'M7.2 原因指向 deny-list'
Assert-True (Test-Path -LiteralPath (Join-Path $denyChild 'payload.bin')) 'M7.3 deny-list 命中未搬移'
Assert-False (Test-Path -LiteralPath $denyDest) 'M7.4 deny-list 命中不创建目标'
Assert-Equal 0 $denyRes.totals.migrated 'M7.5 deny-list 命中迁移计数为 0'

Write-Host 'M8 高风险档默认只建议'

$highSource = New-TestDir $root 'high-source' 2048
$highDest = Join-Path $root 'high-dest'
$highRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $highSource $highDest -Risk 'high')) -Config @{} -Now $now -Profile 'apply'
$highAction = @($highRes.actions)[0]
Assert-Equal 'skipped' $highAction.status 'M8.1 高风险档默认不执行'
Assert-Match ([string]$highAction.reason) '高风险' 'M8.2 原因指向高风险档'
Assert-True (Test-Path -LiteralPath (Join-Path $highSource 'payload.bin')) 'M8.3 高风险档默认未搬移'
Assert-False (Test-Path -LiteralPath $highDest) 'M8.4 高风险档默认不创建目标'

$highOpenSource = New-TestDir $root 'high-open-source' 2048
$highOpenDest = Join-Path $root 'high-open-dest'
$highOpenRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $highOpenSource $highOpenDest -Risk 'high')) -Config @{} -Now $now -Profile 'apply' -HighRisk $true
$highOpenAction = @($highOpenRes.actions)[0]
Assert-Equal 'migrated' $highOpenAction.status 'M8.5 显式开启后高风险档执行'
Assert-True (Test-Path -LiteralPath (Join-Path $highOpenDest 'payload.bin')) 'M8.6 显式开启后数据搬到目标'

Write-Host 'M9 无提权降级'

$eleSource = New-TestDir $root 'ele-source' 2048
$eleDest = Join-Path $root 'ele-dest'
$eleRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $eleSource $eleDest -Elevated 'yes')) -Config @{} -Now $now -Profile 'apply' -Elevated $false
$eleAction = @($eleRes.actions)[0]
Assert-Equal 'skipped' $eleAction.status 'M9.1 无提权时需提权条目降级为只报告'
Assert-Match ([string]$eleAction.reason) '管理员' 'M9.2 原因指向无管理员权限'
Assert-True (Test-Path -LiteralPath (Join-Path $eleSource 'payload.bin')) 'M9.3 降级后未搬移'
Assert-False (Test-Path -LiteralPath $eleDest) 'M9.4 降级后不创建目标'

$eleOkSource = New-TestDir $root 'ele-ok-source' 2048
$eleOkDest = Join-Path $root 'ele-ok-dest'
$eleOkRes = Invoke-HostMigrate -Candidates @((New-MigrateCand $eleOkSource $eleOkDest -Elevated 'yes')) -Config @{} -Now $now -Profile 'apply' -Elevated $true
$eleOkAction = @($eleOkRes.actions)[0]
Assert-Equal 'migrated' $eleOkAction.status 'M9.5 有管理员权限时执行'
Assert-True (Test-Path -LiteralPath (Join-Path $eleOkDest 'payload.bin')) 'M9.6 有管理员权限时数据搬到目标'

Complete-Tests -Suite 'migrate'
