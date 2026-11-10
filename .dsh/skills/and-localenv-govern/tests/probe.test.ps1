# ================================================================
# @component: and-localenv-govern/tests/probe
# @desc:      存活探针契约——八路信号采集结构、归一化与合并、单次采集
#              复用、失败与无命中分账、三态判定矩阵、marker 白名单与
#              固定位置探测（不递归）。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$skillRoot = Split-Path -Parent $here
. (Join-Path $here '_testlib.ps1')
. (Join-Path $skillRoot 'scripts/lib/probe.ps1')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function New-FixtureDir {
    param([string]$Name)
    $path = Join-Path (New-TestRoot $Name) 'app'
    [void](New-Item -ItemType Directory -Path $path -Force)
    return $path
}

# 构造假信号：ordered route -> {route; ok; hits; error}，与真实结构同形。
function New-FakeSignals {
    param([hashtable]$Overrides = @{})
    $signals = [ordered]@{}
    foreach ($route in (Get-HostCleanProbeRouteNames)) {
        $entry = @{ ok = $true; hits = @(); error = '' }
        if ($Overrides.ContainsKey($route)) { $entry = $Overrides[$route] }
        $signals[$route] = [pscustomobject]@{
            route = $route
            ok    = [bool]$entry.ok
            hits  = @($entry.hits)
            error = [string]$entry.error
        }
    }
    return $signals
}

Write-Host 'P1 采集契约（八路结构与字段）'

$routes = Get-HostCleanProbeRouteNames
Assert-Equal 8 $routes.Count 'P1.1 路由清单为八路'
Assert-True ($routes -contains 'process' -and $routes -contains 'npm-global' -and $routes -contains 'app-switched') 'P1.2 路由清单含代表性路由'

$signals = Get-HostCleanLivenessSignals -Collectors @{
    'process'            = { @('Copilot-Runtime') }
    'path'               = { @('ARKCLI.PS1') }
    'npm-global'         = { @('@andops/cli') }
    'registry-uninstall' = { @('SwitchHosts 4.2.0') }
    'install-dirs'       = { @('Xmind') }
    'user-assist'        = { @('{6D809377}\Tencent\WeChat\WeChat.exe') }
    'mui-cache'          = { @('C:\X\Quark.exe.FriendlyAppName') }
    'app-switched'       = { @('WorkBuddy.WorkBuddy') }
}
Assert-Equal 8 @($signals.Keys).Count 'P1.3 返回结构含且仅含八路'
Assert-Equal 8 @($signals.Keys | Where-Object { $routes -contains $_ }).Count 'P1.4 键名与路由清单一一对应'
$fieldOk = $true
foreach ($route in $routes) {
    $s = $signals[$route]
    if ($null -eq $s -or -not ($s.PSObject.Properties['route'] -and $s.PSObject.Properties['ok'] -and $s.PSObject.Properties['hits'] -and $s.PSObject.Properties['error'])) { $fieldOk = $false }
}
Assert-True $fieldOk 'P1.5 每路含 route / ok / hits / error 四字段'
Assert-Equal 'copilot-runtime' $signals['process'].hits[0] 'P2.1 命中归一化为小写 token'
Assert-Equal 'arkcli.ps1' $signals['path'].hits[0] 'P2.2 PATH 采集器输出归一化为小写'
Assert-Equal '@andops\cli' $signals['npm-global'].hits[0] 'P2.3 npm 包名斜杠方向归一化'

$merged = Get-HostCleanProbeTokens -Signals $signals
Assert-True (@($merged) -contains 'switchhosts 4.2.0' -and @($merged) -contains 'workbuddy.workbuddy') 'P2.4 八路结果可合并为单一 token 集合'

Write-Host 'P4 失败与无命中分账'

$failingCollectors = @{
    'process'            = { throw '进程表权限不足' }
    'path'               = { @() }
    'npm-global'         = { throw 'npm 不可用（未安装或不在 PATH）' }
    'registry-uninstall' = { @('SwitchHosts 4.2.0') }
    'install-dirs'       = { @() }
    'user-assist'        = { @() }
    'mui-cache'          = { @() }
    'app-switched'       = { @() }
}
$failSignals = Get-HostCleanLivenessSignals -Collectors $failingCollectors
Assert-False $failSignals['process'].ok 'P4.1 抛错路 ok=false'
Assert-Equal 0 @($failSignals['process'].hits).Count 'P4.2 失败路 hits 为空'
Assert-True ($failSignals['process'].error -ne '') 'P4.3 失败路 error 非空（必填）'
Assert-True ($failSignals['npm-global'].error -match 'npm') 'P4.4 失败原因保留原始信息'
Assert-True $failSignals['registry-uninstall'].ok 'P4.5 其余路不受单路失败影响'
Assert-Equal 'switchhosts 4.2.0' $failSignals['registry-uninstall'].hits[0] 'P4.6 未失败路的命中不受影响'
Assert-True $failSignals['path'].ok 'P4.7 无命中路 ok=true（与失败区分）'

Write-Host 'P3 判定不触发采集（采集一次、判定复用）'
$callCount = @{ process = 0; path = 0; 'npm-global' = 0; 'registry-uninstall' = 0; 'install-dirs' = 0; 'user-assist' = 0; 'mui-cache' = 0; 'app-switched' = 0 }
$countingCollectors = @{
    'process'            = { $script:callCount['process']++; @('copilot-runtime') }
    'path'               = { $script:callCount['path']++; @() }
    'npm-global'         = { $script:callCount['npm-global']++; @() }
    'registry-uninstall' = { $script:callCount['registry-uninstall']++; @() }
    'install-dirs'       = { $script:callCount['install-dirs']++; @() }
    'user-assist'        = { $script:callCount['user-assist']++; @() }
    'mui-cache'          = { $script:callCount['mui-cache']++; @() }
    'app-switched'       = { $script:callCount['app-switched']++; @() }
}
$sharedSignals = Get-HostCleanLivenessSignals -Collectors $countingCollectors
$manyRoot = New-TestRoot 'probe-many'
$manyDirs = @()
for ($i = 0; $i -lt 5; $i++) {
    $d = Join-Path $manyRoot ("tool" + $i)
    [void](New-Item -ItemType Directory -Path $d -Force)
    $manyDirs += $d
}
foreach ($d in $manyDirs) { [void](Get-HostCleanLivenessVerdict -Path $d -Signals $sharedSignals) }
$totalCalls = ($callCount.Values | Measure-Object -Sum).Sum
Assert-Equal 8 $totalCalls 'P3.1 判定 N 个目录不触发二次采集（采集仍为单轮一次 8 路）'

Write-Host 'P5 三态判定矩阵'

$aliveSignals = New-FakeSignals -Overrides @{ 'process' = @{ ok = $true; hits = @('copilot-runtime') } }
$aliveDir = New-FixtureDir 'alive'
$v = Get-HostCleanLivenessVerdict -Path $aliveDir -DirName 'copilot' -Signals $aliveSignals
Assert-Equal 'alive' $v.verdict 'P5.1 任一路命中判 alive'
Assert-True (@($v.hit_routes) -contains 'process') 'P5.2 alive 附命中路由'
Assert-Equal 0 @($v.failed_routes).Count 'P5.3 alive 无失败路由'

$orphanDir = New-FixtureDir 'orphan'
[void](New-Item -ItemType Directory -Path (Join-Path $orphanDir 'skills') -Force)
[IO.File]::WriteAllText((Join-Path $orphanDir 'skills\.arkcli-managed-skills.json'), '{}', $utf8NoBom)
$emptySignals = New-FakeSignals
$v = Get-HostCleanLivenessVerdict -Path $orphanDir -Signals $emptySignals
Assert-Equal 'orphan' $v.verdict 'P5.4 八路全空且命中 marker 判 orphan'
Assert-True (@($v.markers) -match 'arkcli').Count -ge 1 'P5.5 orphan 附 marker 出处'

$deadDir = New-FixtureDir 'dead'
$v = Get-HostCleanLivenessVerdict -Path $deadDir -DirName 'sheetagent' -Signals $emptySignals
Assert-Equal 'undetermined' $v.verdict 'P5.6 八路全空且无 marker 停留 undetermined'

$failWithMarker = New-FakeSignals -Overrides @{ 'process' = @{ ok = $false; hits = @(); error = '进程表权限不足' } }
$v = Get-HostCleanLivenessVerdict -Path $orphanDir -Signals $failWithMarker
Assert-Equal 'undetermined' $v.verdict 'P5.7 失败态优先于无 marker 态（有 marker 也不判 orphan）'
Assert-True (([string]$v.reason) -match '探针失败路由') 'P5.8 失败态原因附失败路由清单'
Assert-True (@($v.failed_routes) -contains 'process') 'P5.9 失败路由记账'

$failHitSignals = New-FakeSignals -Overrides @{
    'process' = @{ ok = $false; hits = @(); error = '进程表权限不足' }
    'path'    = @{ ok = $true; hits = @('arkcli.ps1') }
}
$v = Get-HostCleanLivenessVerdict -Path $aliveDir -DirName 'arkcli' -Signals $failHitSignals
Assert-Equal 'alive' $v.verdict 'P5.10 命中态优先于失败态（命中即证明活着）'
Assert-True (@($v.failed_routes) -contains 'process') 'P5.11 alive 仍透出失败路由供报告记账'

Write-Host 'P6 marker 白名单（固定相对位置，不递归）'

$m1 = New-FixtureDir 'm1'; [void](New-Item -ItemType Directory -Path (Join-Path $m1 'skills') -Force); [IO.File]::WriteAllText((Join-Path $m1 'skills\.arkcli-managed-skills.json'), '{}', $utf8NoBom)
Assert-Equal 1 @(Get-HostCleanLivenessMarkers -Path $m1).Count 'P6.1 arkcli 托管清单命中'
Assert-Match ([string](@(Get-HostCleanLivenessMarkers -Path $m1))[0]) 'arkcli' 'P6.2 arkcli marker 出处含分发器名'

$m2 = New-FixtureDir 'm2'; [void](New-Item -ItemType Directory -Path (Join-Path $m2 'skills\teamai') -Force)
$m2m = @(Get-HostCleanLivenessMarkers -Path $m2)
Assert-Equal 1 $m2m.Count 'P6.3 teamai 分发 skill 目录命中'
Assert-Match ([string]$m2m[0]) 'teamai' 'P6.4 teamai marker 出处含分发器名'

$m3 = New-FixtureDir 'm3'
[IO.File]::WriteAllText((Join-Path $m3 'settings.json'), '{ "hooks": { "SessionStart": [ { "description": "[teamai] Hook dispatch session-start" } ] } }', $utf8NoBom)
$m3m = @(Get-HostCleanLivenessMarkers -Path $m3)
Assert-Equal 1 $m3m.Count 'P6.5 settings.json 的 teamai hooks 描述命中（定向读取）'
Assert-Match ([string]$m3m[0]) 'Hook dispatch' 'P6.6 teamai hooks marker 出处含描述片段'

$m4 = New-FixtureDir 'm4'; [void](New-Item -ItemType Directory -Path (Join-Path $m4 'bin') -Force); [IO.File]::WriteAllText((Join-Path $m4 'state.json'), '{}', $utf8NoBom)
Assert-Equal 1 @(Get-HostCleanLivenessMarkers -Path $m4).Count 'P6.7 state.json+bin 布局命中（组合签名）'

$m5 = New-FixtureDir 'm5'; [IO.File]::WriteAllText((Join-Path $m5 'config.json'), '{}', $utf8NoBom)
Assert-Equal 0 @(Get-HostCleanLivenessMarkers -Path $m5).Count 'P6.8 非白名单文件（config.json）不命中'

$m6 = New-FixtureDir 'm6'; [void](New-Item -ItemType Directory -Path (Join-Path $m6 'skills\deep') -Force); [IO.File]::WriteAllText((Join-Path $m6 'skills\deep\.arkcli-managed-skills.json'), '{}', $utf8NoBom)
Assert-Equal 0 @(Get-HostCleanLivenessMarkers -Path $m6).Count 'P6.9 深层相似文件不命中（只查固定相对位置，不下探）'

$m7 = New-FixtureDir 'm7'
$bigDir = Join-Path $m7 'big'
[void](New-Item -ItemType Directory -Path $bigDir -Force)
for ($i = 0; $i -lt 500; $i++) { [IO.File]::WriteAllText((Join-Path $bigDir ("f" + $i + ".bin")), 'x', $utf8NoBom) }
$watch = [Diagnostics.Stopwatch]::StartNew()
$m7m = @(Get-HostCleanLivenessMarkers -Path $m7)
$watch.Stop()
Assert-Equal 0 $m7m.Count 'P7.1 大量无关文件不产生 marker'
Assert-True ($watch.ElapsedMilliseconds -lt 5000) ('P7.2 marker 探测不递归读取目录内容（500 文件目录 ' + $watch.ElapsedMilliseconds + ' ms）')

$m8 = New-FixtureDir 'm8'; [void](New-Item -ItemType Directory -Path (Join-Path $m8 'skills') -Force); [IO.File]::WriteAllText((Join-Path $m8 'skills\.arkcli-managed-skills.json'), '{}', $utf8NoBom)
[void](New-Item -ItemType Directory -Path (Join-Path $m8 'skills\teamai') -Force)
Assert-Equal 2 @(Get-HostCleanLivenessMarkers -Path $m8).Count 'P8.1 双分发器 marker 同时命中（计数为 2）'
$v8 = Get-HostCleanLivenessVerdict -Path $m8 -DirName 'codebuddy' -Signals $emptySignals
Assert-Equal 'orphan' $v8.verdict 'P8.2 双分发器检测点判 orphan'
Assert-Equal 2 @($v8.markers).Count 'P8.3 orphan 结果携带全部 marker 出处'

Complete-Tests -Suite 'probe'
