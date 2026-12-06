# ================================================================
# @component: aind-localenv/tests/docs-consistency
# @desc:      项目文档同步——三处 skill 计数与 skills/aind-* 目录数一致、
#              入口矩阵含 aind-localenv 行、运行手册含本能力运行说明、
#              根 README 提及本能力。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$repoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $here)))
. (Join-Path $here '_testlib.ps1')

function Get-DocText {
    param([string]$RelativePath)
    $path = Join-Path $repoRoot $RelativePath
    if (-not (Test-Path -LiteralPath $path)) { return '' }
    return (Get-Content -LiteralPath $path -Raw -Encoding UTF8)
}

function Get-FirstGroup {
    param([string]$Text, [string]$Pattern)
    $m = [regex]::Match($Text, $Pattern)
    if (-not $m.Success) { return '' }
    return $m.Groups[1].Value
}

$actualCount = @(Get-ChildItem -LiteralPath (Join-Path $repoRoot 'skills') -Directory -Filter 'aind-*').Count
Write-Host ('skill 目录数 = ' + $actualCount)

$business = Get-DocText 'docs/architecture/business.md'
$skillReadme = Get-DocText 'docs/technical/skill-system/README.md'
$matrix = Get-DocText 'docs/technical/skill-system/entry-matrix.md'
$manual = Get-DocText 'docs/user-guide/ops-skills-manual.md'
$rootReadme = Get-DocText 'README.md'

Write-Host 'D1 计数一致'

$businessHeading = Get-FirstGroup $business '能力地图（(\d+) 个 skill）'
Assert-Equal $actualCount $businessHeading 'D1.1 business.md 标题计数与目录数一致'

$businessBody = Get-FirstGroup $business '`skills/` 下 (\d+) 个 skill'
Assert-Equal $actualCount $businessBody 'D1.2 business.md 正文计数与目录数一致'

$readmeScope = Get-FirstGroup $skillReadme '（(\d+) 个 `aind-\*` skill'
Assert-Equal $actualCount $readmeScope 'D1.3 skill-system README 定位计数一致'

$readmeRange = Get-FirstGroup $skillReadme '\*\*范围\*\*：(\d+) 个 skill'
Assert-Equal $actualCount $readmeRange 'D1.4 skill-system README 范围计数一致'

$matrixCount = Get-FirstGroup $matrix '(\d+) 个 skill 的\*\*执行入口'
Assert-Equal $actualCount $matrixCount 'D1.5 entry-matrix 计数一致'

Write-Host 'D2 入口矩阵行'

Assert-Match $matrix '\| `aind-localenv` \|' 'D2.1 entry-matrix 含 aind-localenv 行'
$hostRow = [regex]::Match($matrix, '(?m)^\| `aind-localenv` \|.*$')
Assert-True $hostRow.Success 'D2.2 aind-localenv 行为完整表格行'
if ($hostRow.Success) {
    $cells = @($hostRow.Value.Split('|') | Where-Object { $_.Trim() -ne '' })
    Assert-True ($cells.Count -ge 4) ('D2.3 行含执行入口 / 操作对象 / 主产物三列（实际 ' + $cells.Count + ' 列）')
}

Write-Host 'D3 运行手册'

Assert-Match $manual 'aind-localenv' 'D3.1 手册提及 aind-localenv'
Assert-Match $manual 'report-only' 'D3.2 手册说明档位'
Assert-Match $manual 'dev-notes/host' 'D3.3 手册说明产物位置'
Assert-Match $manual 'migrate' 'D3.4 手册覆盖 migrate 动作'
Assert-Match $manual 'clean' 'D3.5 手册覆盖 clean 动作'

Write-Host 'D4 根 README'

Assert-Match $rootReadme 'aind-localenv' 'D4.1 README 提及本能力'

Write-Host 'D5 机器声明路径'

# 声明面根解析顺序：.dsh/aindops.yaml（本仓 / DSH 装配面）→ .opencode/aindops.yaml（opencode 装配面）→
# .opencode/andops.yaml（产品更名过渡期兼容）。找不到任何声明面 -> 显式失败（[禁止] 静默跳过）。
$declCandidates = @(
    (Join-Path $repoRoot '.dsh/aindops.yaml'),
    (Join-Path $repoRoot '.opencode/aindops.yaml'),
    (Join-Path $repoRoot '.opencode/andops.yaml')
)
$andopsPath = $null
foreach ($cand in $declCandidates) {
    if (Test-Path -LiteralPath $cand) { $andopsPath = $cand; break }
}
Assert-True ($null -ne $andopsPath) ('D5.0 找到声明面（候选：' + ($declCandidates -join ' / ') + '）')
$andopsText = ''
if ($null -ne $andopsPath) {
    $andopsText = Get-Content -LiteralPath $andopsPath -Raw -Encoding UTF8
    Write-Host ('  声明面实际读取：' + $andopsPath)
}

# 旧名（改名前的能力名）与本 change 前的文档旧键，拼装后再匹配：既守住「声明面无旧键」，
# 又不在活跃面留下旧名字面量（改名终检要求 0 命中）。
$legacyNames = @(
    ('and-' + 'host-govern'),
    ('and-' + 'host-clean'),
    ('and-' + 'localenv-govern'),
    ('and-' + 'localenv-clean'),
    ('aind-localenv' + '-clean'),
    ('aind-localenv' + '-migrate')
)
if ($null -ne $andopsPath) {
    # 逐行解析而非跨行正则（避免灾难性回溯）：取 skills: 下缩进 2 的键。
    $andopsLines = @(Get-Content -LiteralPath $andopsPath)
    $skillsIndex = -1
    for ($i = 0; $i -lt $andopsLines.Count; $i++) {
        if ($andopsLines[$i] -match '^skills:\s*$') { $skillsIndex = $i; break }
    }
    $declKeys = @()
    if ($skillsIndex -ge 0) {
        for ($i = $skillsIndex + 1; $i -lt $andopsLines.Count; $i++) {
            $line = $andopsLines[$i]
            if ($line -match '^\S') { break }
            if ($line -match '^\s*#') { continue }
            $km = [regex]::Match($line, '^  ([A-Za-z0-9._-]+):')
            if ($km.Success) { $declKeys += $km.Groups[1].Value }
        }
    }
    Assert-True ($declKeys -contains 'aind-localenv') ('D5.1 声明键位于 skills.aind-localenv（实际：' + $andopsPath + '）')
    foreach ($legacy in $legacyNames) {
        Assert-False ($declKeys -contains $legacy) ('D5.2 声明面无旧键残留：' + $legacy)
    }
}

Write-Host 'D6 机制名与标准一致'

# 机制名的单一权威是 `references/cleanup-standards.md`（§六.9：openspec 不设能力 specs）；
# 旧断言曾指向已归档 change 的 spec，路径失效后静默不跑，等于假覆盖，故只保留标准侧断言。
$standards = Get-DocText 'skills/aind-localenv/references/cleanup-standards.md'

foreach ($mechanism in @('age-sweep', 'file-sweep', 'official-cmd', 'admin-gated', 'special', 'app-reclaim')) {
    Assert-Match $standards ([regex]::Escape('`' + $mechanism + '`')) ('D6 标准含机制 ' + $mechanism)
}
Assert-False ($standards -match '四机制') 'D6.1 标准不再声明四机制'
Assert-Match $standards 'file_cap' 'D6.2 标准登记 file_cap'
Assert-Match $standards '部分删除' 'D6.3 标准登记部分删除分节'
Assert-Match $standards '子条目优先' 'D6.4 标准登记重叠去重的子条目优先'
Assert-Match $standards '单文件' 'D6.5 标准登记单文件判据'
Assert-Match $standards ([regex]::Escape('`app`')) 'D6.6 标准登记 app 域'
Assert-Match $standards '适配器契约' 'D6.7 标准登记适配器契约'
Assert-Match $standards 'promoted' 'D6.8 标准登记建议箱 promoted 态'
Assert-Match $standards 'dismissed' 'D6.9 标准登记建议箱 dismissed 态'
Assert-Match $standards '去重键按域分叉' 'D6.10 标准登记去重键分叉'

Write-Host 'D6b 探针入参与标准登记'

$skillMd = Get-DocText 'skills/aind-localenv/SKILL.md'
$probeKeyIndex = 0
foreach ($probeKey in @('probe_roots', 'probe_depth', 'probe_budget_seconds')) {
    $probeKeyIndex++
    Assert-Match $skillMd ([regex]::Escape('`' + $probeKey + '`')) ('D6b.' + $probeKeyIndex + ' SKILL.md 入参表含 ' + $probeKey)
}

$probeRouteIndex = 3
foreach ($probeRoute in @('process', 'path', 'npm-global', 'registry-uninstall', 'install-dirs', 'user-assist', 'mui-cache', 'app-switched')) {
    $probeRouteIndex++
    Assert-Match $standards ([regex]::Escape('`' + $probeRoute + '`')) ('D6b.' + $probeRouteIndex + ' 标准含探针路由 ' + $probeRoute)
}
foreach ($verdictState in @('alive', 'orphan', 'undetermined')) {
    $probeRouteIndex++
    Assert-Match $standards ([regex]::Escape('`' + $verdictState + '`')) ('D6b.' + $probeRouteIndex + ' 标准含三态之一 ' + $verdictState)
}
$probeRouteIndex++
Assert-Match $standards 'marker' ('D6b.' + $probeRouteIndex + ' 标准登记 marker 白名单')
$probeRouteIndex++
Assert-Match $standards 'arkcli-managed-skills' ('D6b.' + $probeRouteIndex + ' 标准登记 arkcli marker 出处')
$probeRouteIndex++
Assert-Match $standards 'Hook dispatch' ('D6b.' + $probeRouteIndex + ' 标准登记 teamai hooks marker 出处')
$probeRouteIndex++
Assert-Match $standards '探针失败' ('D6b.' + $probeRouteIndex + ' 标准登记探针失败降级纪律')
$probeRouteIndex++
Assert-Match $standards ([regex]::Escape('`probe_budget_seconds`')) ('D6b.' + $probeRouteIndex + ' 标准登记 probe_budget_seconds')
$probeRouteIndex++
Assert-Match $standards '全局预算' ('D6b.' + $probeRouteIndex + ' 标准登记体积结算全局预算语义')

Write-Host 'D6c SKILL.md 义务六类与安全红线守护'

$redlineStart = $skillMd.IndexOf('## 安全红线')
$obligStart = $skillMd.IndexOf('## 需要做的事（义务）')
Assert-True (($redlineStart -ge 0) -and ($obligStart -gt $redlineStart)) 'D6c.1 定位安全红线与义务两节'
$redlineText = ''
$obligText = ''
if (($redlineStart -ge 0) -and ($obligStart -gt $redlineStart)) {
    $redlineText = $skillMd.Substring($redlineStart, $obligStart - $redlineStart)
    $obligText = $skillMd.Substring($obligStart)
}
Assert-Match $obligText '六类信号' 'D6c.2 义务条目升级为六类信号'
Assert-Match $obligText 'orphan-app' 'D6c.3 义务含 orphan-app'
Assert-Match $obligText '孤儿候选只建议' 'D6c.4 义务含孤儿候选只建议不删除'
Assert-Match $obligText 'undetermined' 'D6c.5 义务含探针失败落 undetermined'
Assert-False ($redlineText -match 'orphan') 'D6c.6 安全红线节未因探针扩边（无 orphan 字样）'
Assert-True ($redlineText -match '机制闭集') 'D6c.7 安全红线机制闭集款保持原样'

Write-Host 'D6d 用户手册孤儿候选与探针入参'

$manualText = Get-DocText 'docs/user-guide/ops-skills-manual.md'
Assert-True ($manualText.Length -gt 0) 'D6d.1 用户手册可读'
Assert-Match $manualText '孤儿候选' 'D6d.2 手册含孤儿候选说明'
Assert-Match $manualText '只建议、不进动作边界' 'D6d.3 手册写明孤儿候选只建议不进边界'
Assert-Match $manualText 'undetermined' 'D6d.4 手册含探针失败降级语义'
Assert-Match $manualText ([regex]::Escape('`probe_roots`')) 'D6d.5 手册含 probe_roots'
Assert-Match $manualText ([regex]::Escape('`probe_depth`')) 'D6d.6 手册含 probe_depth'
Assert-Match $manualText ([regex]::Escape('`probe_budget_seconds`')) 'D6d.7 手册含 probe_budget_seconds'

Write-Host 'D7 命令面模板不带作用域硬编码'

$commandTemplate = Get-DocText 'cli/templates/command.md'
Assert-True ($commandTemplate.Length -gt 0) 'D7.1 命令面模板存在'
Assert-False ($commandTemplate -match '只处理当前 worktree') 'D7.2 命令面模板不含作用域硬编码'

$commandDir = Join-Path $repoRoot '.opencode/commands'
$commandFiles = @(Get-ChildItem -LiteralPath $commandDir -Filter '*.md' -File -ErrorAction SilentlyContinue)
Assert-True ($commandFiles.Count -gt 0) 'D7.3 命令面文件存在'
$offenders = @($commandFiles | Where-Object { (Get-Content -LiteralPath $_.FullName -Raw -Encoding UTF8) -match '只处理当前 worktree' })
Assert-Equal 0 $offenders.Count ('D7.4 再生命令面不含作用域硬编码（命中 ' + $offenders.Count + '）')

Complete-Tests -Suite 'docs-consistency'
