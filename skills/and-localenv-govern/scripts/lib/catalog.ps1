# ================================================================
# @component: and-localenv-govern/scripts/lib/catalog
# @desc:      catalog 声明读取与校验——按动作分两表：清理表八列
#              （域 / 对象 / 机制 / 参数 / 风险档 / 影响范围 / 提权 / 备注），
#              迁移表十一列（域 / 源 / 机制 / 参数 / 目标 / 校验 / 回滚 /
#              风险档 / 影响范围 / 提权 / 备注）；域 / 机制族 / scope 闭集、
#              系统域禁裸删、系统目录禁迁移、风险档枚举；
#              去重键按域分叉（app 用 (target, param)，其余用 target）；
#              非法行拒收并记账，绝不猜测执行。
# @type:      impl
# ================================================================

$script:HostGovernKinds = @('clean', 'migrate')
$script:HostCleanMechanisms = @('age-sweep', 'file-sweep', 'official-cmd', 'admin-gated', 'special', 'app-reclaim')
$script:HostMigrateMechanisms = @('config-redirect', 'move-link', 'official-relocate')
$script:HostGovernDomains = @('user', 'pkg', 'system', 'special', 'app')
# app 域与 app-reclaim 机制互斥绑定：两者必须同现，且不与其他域 / 机制混用。
$script:HostCleanAppDomain = 'app'
$script:HostCleanAppMechanism = 'app-reclaim'
$script:HostCleanAppIdPattern = '^[a-z0-9][a-z0-9-]*$'
$script:HostGovernScopes = @('user', 'machine')
$script:HostGovernRisks = @('safe', 'medium', 'high')
$script:HostCleanSystemMechanisms = @('official-cmd', 'special')
$script:HostCleanPathMechanisms = @('age-sweep', 'file-sweep', 'admin-gated')
$script:HostGovernSystemDirs = @(
    'C:\Windows',
    'C:\Windows\WinSxS',
    'C:\Windows\System32',
    'C:\Windows\Installer',
    'C:\Windows\System32\DriverStore'
)

function Get-HostGovernKinds {
    return $script:HostGovernKinds
}

function Get-HostCleanMechanisms {
    param([string]$Kind = 'clean')
    if ($Kind -eq 'migrate') { return $script:HostMigrateMechanisms }
    return $script:HostCleanMechanisms
}

function Get-HostCleanDomains {
    return $script:HostGovernDomains
}

function Get-HostGovernScopes {
    return $script:HostGovernScopes
}

function Expand-HostCleanPath {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return $Path }
    if ($Path -eq '-') { return '-' }
    $expanded = [Environment]::ExpandEnvironmentVariables($Path)
    # 存在的目标 [必须] 归一为长路径：环境变量可能是 8.3 短路径，短 / 长混用会
    # 破坏 deny-list 与边界比较（两者都按字符串前缀判定）。
    if ($expanded -notmatch '[*?]') {
        $item = Get-Item -LiteralPath $expanded -Force -ErrorAction SilentlyContinue
        if ($null -ne $item) { return $item.FullName }
    }
    return $expanded
}

function Test-HostGovernSystemPath {
    param([string]$Path)

    $expanded = Expand-HostCleanPath -Path $Path
    if ([string]::IsNullOrWhiteSpace($expanded) -or $expanded -eq '-') { return $false }
    $normalized = $expanded.TrimEnd('\')
    foreach ($dir in $script:HostGovernSystemDirs) {
        if ($normalized.Equals($dir, [StringComparison]::OrdinalIgnoreCase)) { return $true }
        if ($normalized.StartsWith($dir + '\', [StringComparison]::OrdinalIgnoreCase)) { return $true }
    }
    return $false
}

function Test-HostCleanCatalogRow {
    param($Fields, [int]$LineNumber = 0, [string]$Kind = 'clean')

    $kindNormalized = ([string]$Kind).Trim().ToLowerInvariant()
    if ($script:HostGovernKinds -notcontains $kindNormalized) { $kindNormalized = 'clean' }

    function New-Reject {
        param([string]$Reason)
        return @{ ok = $false; line = $LineNumber; reason = $Reason; entry = $null }
    }

    if ($null -eq $Fields) { return New-Reject '空行' }
    $cols = @($Fields)
    $expected = 8
    if ($kindNormalized -eq 'migrate') { $expected = 11 }
    if ($cols.Count -ne $expected) { return New-Reject ("列数应为 " + $expected + "，实际 " + $cols.Count) }

    $domain = ([string]$cols[0]).Trim().ToLowerInvariant()
    $targetRaw = ([string]$cols[1]).Trim()
    $mechanism = ([string]$cols[2]).Trim().ToLowerInvariant()
    $param = ([string]$cols[3]).Trim()

    if ($kindNormalized -eq 'migrate') {
        $destination = ([string]$cols[4]).Trim()
        $verify = ([string]$cols[5]).Trim()
        $rollback = ([string]$cols[6]).Trim()
        $risk = ([string]$cols[7]).Trim().ToLowerInvariant()
        $scope = ([string]$cols[8]).Trim().ToLowerInvariant()
        $elevated = ([string]$cols[9]).Trim().ToLowerInvariant()
        $note = ([string]$cols[10]).Trim().TrimEnd("`r")
    } else {
        $destination = ''
        $verify = ''
        $rollback = ''
        $risk = ([string]$cols[4]).Trim().ToLowerInvariant()
        $scope = ([string]$cols[5]).Trim().ToLowerInvariant()
        $elevated = ([string]$cols[6]).Trim().ToLowerInvariant()
        $note = ([string]$cols[7]).Trim().TrimEnd("`r")
    }

    if ([string]::IsNullOrWhiteSpace($domain)) { return New-Reject '域为空' }
    if ($script:HostGovernDomains -notcontains $domain) { return New-Reject ("未知域：" + $domain) }
    if ([string]::IsNullOrWhiteSpace($targetRaw)) { return New-Reject '对象为空' }
    if ([string]::IsNullOrWhiteSpace($mechanism)) { return New-Reject '机制为空' }
    $mechanisms = Get-HostCleanMechanisms -Kind $kindNormalized
    if ($mechanisms -notcontains $mechanism) {
        return New-Reject ("机制不在" + $kindNormalized + "闭集：" + $mechanism)
    }
    if ($script:HostGovernRisks -notcontains $risk) { return New-Reject ("未知风险档：" + $risk) }
    if ($script:HostGovernScopes -notcontains $scope) { return New-Reject ("未知影响范围：" + $scope) }
    if ($elevated -ne 'yes' -and $elevated -ne 'no') { return New-Reject ("提权列应为 yes/no，实际 " + $elevated) }
    if ([string]::IsNullOrWhiteSpace($note)) { return New-Reject '备注为空' }

    if ($kindNormalized -eq 'clean') {
        # 域 × 机制互斥绑定：app 域只允许 app-reclaim，app-reclaim 只允许 app 域。
        $isAppDomain = ($domain -eq $script:HostCleanAppDomain)
        $isAppMechanism = ($mechanism -eq $script:HostCleanAppMechanism)
        if ($isAppDomain -and -not $isAppMechanism) {
            return New-Reject ('app 域只允许 ' + $script:HostCleanAppMechanism + '，实际 ' + $mechanism)
        }
        if ($isAppMechanism -and -not $isAppDomain) {
            return New-Reject ($script:HostCleanAppMechanism + ' 只允许 app 域，实际域 ' + $domain)
        }
        if ($isAppDomain) {
            if ($targetRaw -cnotmatch $script:HostCleanAppIdPattern) {
                return New-Reject ('app 行 target 应为小写标识（' + $script:HostCleanAppIdPattern + '）：' + $targetRaw)
            }
            if ($param -cnotmatch $script:HostCleanAppIdPattern) {
                return New-Reject ('app 行 param 应为小写动作标识：' + $param)
            }
            if ($elevated -ne 'no') {
                return New-Reject 'app 行提权列必须为 no（应用状态回收不做提权动作）'
            }
        }
    }

    if ($kindNormalized -eq 'migrate') {
        if ([string]::IsNullOrWhiteSpace($destination)) { return New-Reject '迁移目标为空' }
        if ([string]::IsNullOrWhiteSpace($verify)) { return New-Reject '校验列为空' }
        if ([string]::IsNullOrWhiteSpace($rollback)) { return New-Reject '回滚列为空' }
        if (Test-HostGovernSystemPath -Path $targetRaw) {
            return New-Reject ("系统目录禁迁移：" + $targetRaw)
        }
    } else {
        if ($domain -eq 'system' -and $script:HostCleanSystemMechanisms -notcontains $mechanism) {
            return New-Reject ("系统域禁裸删（机制 " + $mechanism + "）")
        }
        if ($mechanism -eq 'file-sweep' -and $targetRaw -eq '-') {
            return New-Reject 'file-sweep 需要真实目录路径'
        }
        if ($mechanism -eq 'official-cmd' -and ([string]::IsNullOrWhiteSpace($param) -or $param -eq '-')) {
            return New-Reject 'official-cmd 缺命令参数'
        }
        if ($mechanism -eq 'special' -and ([string]::IsNullOrWhiteSpace($param) -or $param -eq '-')) {
            return New-Reject 'special 缺专有标识'
        }
        if ($script:HostCleanPathMechanisms -contains $mechanism -and $param -ne '-' -and $param -ne '') {
            $age = 0
            if (-not [int]::TryParse($param, [ref]$age) -or $age -le 0) {
                return New-Reject ("年龄参数应为正整数或 -，实际 " + $param)
            }
        }
    }

    $expandedTarget = Expand-HostCleanPath -Path $targetRaw
    $entry = [pscustomobject]@{
        kind       = $kindNormalized
        domain     = $domain
        target     = $expandedTarget
        target_raw = $targetRaw
        mechanism  = $mechanism
        param      = $param
        risk       = $risk
        scope      = $scope
        elevated   = $elevated
        note       = $note
        line       = $LineNumber
    }
    if ($kindNormalized -eq 'migrate') {
        $entry | Add-Member -NotePropertyName source -NotePropertyValue $expandedTarget
        $entry | Add-Member -NotePropertyName source_raw -NotePropertyValue $targetRaw
        $entry | Add-Member -NotePropertyName destination -NotePropertyValue $destination
        $entry | Add-Member -NotePropertyName verify -NotePropertyValue $verify
        $entry | Add-Member -NotePropertyName rollback -NotePropertyValue $rollback
    }
    return @{ ok = $true; line = $LineNumber; reason = ''; entry = $entry }
}

# 去重键按域分叉：跨动作的应用（如 opencode 的五个动作）在 app 域必须能共存，
# 而路径域「同一目标写两行不同年龄参数」是声明自相矛盾，仍按 target 去重。
function Get-HostCleanDedupeKey {
    param($Entry)
    $target = ([string]$Entry.target).ToLowerInvariant()
    if ([string]$Entry.domain -eq $script:HostCleanAppDomain) {
        return ($target + '|' + ([string]$Entry.param).ToLowerInvariant())
    }
    return $target
}

function Read-HostCleanCatalog {
    param([Parameter(Mandatory = $true)][string]$Path, [string]$Kind = 'clean')

    $entries = New-Object System.Collections.ArrayList
    $rejected = New-Object System.Collections.ArrayList
    $seen = @{}

    if (-not (Test-Path -LiteralPath $Path)) {
        [void]$rejected.Add(@{ line = 0; reason = 'catalog 不存在：' + $Path; raw = $Path })
        return @{ path = $Path; kind = $Kind; entries = $entries.ToArray(); rejected = $rejected.ToArray() }
    }

    $lines = Get-Content -LiteralPath $Path -Encoding UTF8
    $lineNumber = 0
    foreach ($line in $lines) {
        $lineNumber++
        if ([string]::IsNullOrWhiteSpace($line)) { continue }
        if ($line.TrimStart().StartsWith('#')) { continue }
        $cols = @($line -split "`t")
        if ($lineNumber -eq 1 -and $cols.Count -gt 0 -and ([string]$cols[0]).Trim().ToLowerInvariant() -eq 'domain') {
            continue
        }

        $check = Test-HostCleanCatalogRow -Fields $cols -LineNumber $lineNumber -Kind $Kind
        if (-not $check.ok) {
            [void]$rejected.Add(@{ line = $lineNumber; reason = $check.reason; raw = $line })
            continue
        }

        $key = Get-HostCleanDedupeKey -Entry $check.entry
        if ($key -ne '-' -and $seen.ContainsKey($key)) {
            $label = [string]$check.entry.target
            if ([string]$check.entry.domain -eq $script:HostCleanAppDomain) {
                $label = $label + '/' + [string]$check.entry.param
            }
            [void]$rejected.Add(@{ line = $lineNumber; reason = '目标重复：' + $label; raw = $line })
            continue
        }
        if ($key -ne '-') { $seen[$key] = $true }
        [void]$entries.Add($check.entry)
    }

    return @{ path = $Path; kind = $Kind; entries = $entries.ToArray(); rejected = $rejected.ToArray() }
}

function Get-HostCleanCatalogPath {
    param([string]$OsName = 'windows', [string]$Kind = 'clean', [string]$SkillRoot = '')

    # 调用方 [推荐] 显式传 SkillRoot；缺省时按「本文件位于 <skill>/scripts/lib」上推三层。
    $root = $SkillRoot
    if ([string]::IsNullOrWhiteSpace($root)) {
        $root = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSCommandPath))
    }
    $kindNormalized = ([string]$Kind).Trim().ToLowerInvariant()
    if ($script:HostGovernKinds -notcontains $kindNormalized) { $kindNormalized = 'clean' }
    $base = $OsName
    if ($OsName -eq 'windows') { $base = 'win' }
    return (Join-Path (Join-Path $root 'locations') ($base + '.' + $kindNormalized + '.tsv'))
}
