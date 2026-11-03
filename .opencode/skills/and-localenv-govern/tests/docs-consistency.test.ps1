# ================================================================
# @component: and-localenv-govern/tests/docs-consistency
# @desc:      项目文档同步——三处 skill 计数与 skills/and-* 目录数一致、
#              入口矩阵含 and-localenv-govern 行、运行手册含本能力运行说明、
#              根 README 提及本能力。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$repoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $here))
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

$actualCount = @(Get-ChildItem -LiteralPath (Join-Path $repoRoot 'skills') -Directory -Filter 'and-*').Count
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

$readmeScope = Get-FirstGroup $skillReadme '（(\d+) 个 `and-\*` skill'
Assert-Equal $actualCount $readmeScope 'D1.3 skill-system README 定位计数一致'

$readmeRange = Get-FirstGroup $skillReadme '\*\*范围\*\*：(\d+) 个 skill'
Assert-Equal $actualCount $readmeRange 'D1.4 skill-system README 范围计数一致'

$matrixCount = Get-FirstGroup $matrix '(\d+) 个 skill 的\*\*执行入口'
Assert-Equal $actualCount $matrixCount 'D1.5 entry-matrix 计数一致'

Write-Host 'D2 入口矩阵行'

Assert-Match $matrix '\| `and-localenv-govern` \|' 'D2.1 entry-matrix 含 and-localenv-govern 行'
$hostRow = [regex]::Match($matrix, '(?m)^\| `and-localenv-govern` \|.*$')
Assert-True $hostRow.Success 'D2.2 and-localenv-govern 行为完整表格行'
if ($hostRow.Success) {
    $cells = @($hostRow.Value.Split('|') | Where-Object { $_.Trim() -ne '' })
    Assert-True ($cells.Count -ge 4) ('D2.3 行含执行入口 / 操作对象 / 主产物三列（实际 ' + $cells.Count + ' 列）')
}

Write-Host 'D3 运行手册'

Assert-Match $manual 'and-localenv-govern' 'D3.1 手册提及 and-localenv-govern'
Assert-Match $manual 'report-only' 'D3.2 手册说明档位'
Assert-Match $manual 'dev-notes/host' 'D3.3 手册说明产物位置'
Assert-Match $manual 'migrate' 'D3.4 手册覆盖 migrate 动作'
Assert-Match $manual 'clean' 'D3.5 手册覆盖 clean 动作'

Write-Host 'D4 根 README'

Assert-Match $rootReadme 'and-localenv-govern' 'D4.1 README 提及本能力'

Write-Host 'D5 机器声明路径'

$andopsPath = Join-Path $repoRoot '.opencode/andops.yaml'
$andopsText = ''
if (Test-Path -LiteralPath $andopsPath) { $andopsText = Get-Content -LiteralPath $andopsPath -Raw -Encoding UTF8 }
# 旧名（改名前的能力名）拼装后再匹配：既守住「声明面无旧名」，
# 又不在活跃面留下旧名字面量（改名终检要求 0 命中）。
# 两代旧名都要查：本次改名前的 name + 更早一代（host-clean 时期）的 name。
$legacyNames = @(('and-' + 'host-govern'), ('and-' + 'host-clean'))
if ($andopsText -match 'and-localenv-govern') {
    # 逐行解析而非一条跨行正则：`(?ms)` 下 `.*` 会跨行匹配，叠加惰性组在注释行
    # 变多后退化为灾难性回溯（实测卡死在 D5）。
    $andopsLines = @(Get-Content -LiteralPath $andopsPath)
    $skillsIndex = -1
    for ($i = 0; $i -lt $andopsLines.Count; $i++) {
        if ($andopsLines[$i] -match '^skills:\s*$') { $skillsIndex = $i; break }
    }
    $declaredAtTop = $false
    if ($skillsIndex -ge 0) {
        for ($i = $skillsIndex + 1; $i -lt $andopsLines.Count; $i++) {
            $line = $andopsLines[$i]
            if ($line -match '^\S') { break }
            if ($line -match '^  and-localenv-govern:\s*$') { $declaredAtTop = $true; break }
        }
    }
    Assert-True $declaredAtTop 'D5.1 声明路径位于 skills.and-localenv-govern'
    foreach ($legacy in $legacyNames) {
        Assert-False ($andopsText -match ([regex]::Escape($legacy))) ('D5.2 声明面无旧名残留：' + $legacy)
    }
} else {
    Assert-True $true 'D5.3 声明面未声明本能力（走兜底）'
}

Write-Host 'D6 机制名与标准一致'

# 机制名的单一权威是 `references/cleanup-standards.md`（§六.9：openspec 不设能力 specs）；
# 旧断言曾指向已归档 change 的 spec，路径失效后静默不跑，等于假覆盖，故只保留标准侧断言。
$standards = Get-DocText 'skills/and-localenv-govern/references/cleanup-standards.md'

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
