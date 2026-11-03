# ================================================================
# @component: and-localenv-govern/scripts/lib/scan
# @desc:      观测（scan）——按 catalog 聚合画像（字节数 / 条目数 /
#              子树最大最后写入时间）、年龄门判定、缺项 no-op、有界未知发现。
#              只读：本文件不执行任何删除。
# @type:      impl
# ================================================================

function Resolve-HostCleanVisitKey {
    param([string]$Path)

    # 目录联接 / 符号链接可能指回祖先：只比字符串路径挡不住环，
    # 必须解开重定向再看去重键。相对目标按链接所在目录解析。
    $current = $Path
    for ($hop = 0; $hop -lt 8; $hop++) {
        $item = Get-Item -LiteralPath $current -Force -ErrorAction SilentlyContinue
        if ($null -eq $item) { break }
        $linkType = ''
        try { $linkType = [string]$item.LinkType } catch { }
        if ($linkType -ne 'Junction' -and $linkType -ne 'SymbolicLink') {
            $current = $item.FullName
            break
        }
        $target = $null
        try { $target = [string](@($item.Target)[0]) } catch { }
        if ([string]::IsNullOrWhiteSpace($target)) {
            $current = $item.FullName
            break
        }
        if (-not [IO.Path]::IsPathRooted($target)) {
            $target = Join-Path (Split-Path -Parent $item.FullName) $target
        }
        $current = $target
    }
    try { $current = [IO.Path]::GetFullPath($current) } catch { }
    return $current.TrimEnd('\').ToLowerInvariant()
}

function Get-HostCleanSubtreeStat {
    param(
        [string]$Path,
        [int]$MaxEntries = 50000,
        [int]$MaxDirectories = 50000,
        [double]$MaxSeconds = 60,
        [int]$AgeDays = 0,
        $Now = $null,
        [string[]]$ExcludePaths = @(),
        [string]$CapName = 'subtree_cap'
    )

    $stat = [pscustomobject]@{
        exists         = $false
        bytes          = [long]0
        entries        = 0
        directories    = 0
        max_last_write = $null
        truncated      = $false
        unreadable     = 0
        undetermined   = $false
        reason         = ''
        stale_files    = 0
        stale_bytes    = [long]0
        fresh_files    = 0
        excluded_bytes = [long]0
    }

    if ([string]::IsNullOrWhiteSpace($Path) -or $Path -eq '-') { return $stat }
    if (-not (Test-Path -LiteralPath $Path)) { return $stat }
    $stat.exists = $true

    $rootItem = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($null -eq $rootItem) {
        $stat.unreadable++
        return $stat
    }

    # 文件粒度判据与排除集只在传入时生效：既有调用方不传 AgeDays / Now /
    # ExcludePaths，四个新字段保持 0，行为与变更前一致。
    $fileGate = ($AgeDays -gt 0 -and $null -ne $Now)
    $excludes = @()
    foreach ($ex in @($ExcludePaths)) {
        if ([string]::IsNullOrWhiteSpace([string]$ex)) { continue }
        $expandedEx = [Environment]::ExpandEnvironmentVariables([string]$ex)
        try { $expandedEx = [IO.Path]::GetFullPath($expandedEx) } catch { }
        $excludes += $expandedEx.TrimEnd('\', '/').ToLowerInvariant()
    }

    if (-not $rootItem.PSIsContainer) {
        $stat.bytes = [long]$rootItem.Length
        $stat.entries = 1
        $stat.max_last_write = $rootItem.LastWriteTime
        if ($fileGate) {
            if ((($Now - $rootItem.LastWriteTime).TotalDays) -ge $AgeDays) {
                $stat.stale_files = 1
                $stat.stale_bytes = [long]$rootItem.Length
            } else {
                $stat.fresh_files = 1
            }
        }
        return $stat
    }

    $watch = [Diagnostics.Stopwatch]::StartNew()
    $visited = @{}
    $rootKey = Resolve-HostCleanVisitKey -Path $Path
    $visited[$rootKey] = $true
    $stat.directories = 1

    $queue = New-Object System.Collections.Queue
    $queue.Enqueue($Path)
    while ($queue.Count -gt 0) {
        if ($MaxSeconds -gt 0 -and $watch.Elapsed.TotalSeconds -ge $MaxSeconds) {
            $stat.undetermined = $true
            $stat.reason = '墙钟上限（' + $MaxSeconds + ' 秒）'
            break
        }
        if ($stat.entries -ge $MaxEntries) {
            $stat.truncated = $true
            $stat.undetermined = $true
            $stat.reason = (Get-HostCleanEntryCapReason -CapName $CapName -Cap $MaxEntries)
            break
        }
        $dir = $queue.Dequeue()
        $children = @(Get-ChildItem -LiteralPath $dir -Force -ErrorAction SilentlyContinue)
        if ($children.Count -eq 0) { continue }
        $breakOuter = $false
        foreach ($child in $children) {
            if ($null -eq $child) { continue }
            if ($child.PSIsContainer) {
                $childKey = Resolve-HostCleanVisitKey -Path $child.FullName
                if ($visited.ContainsKey($childKey)) { continue }
                # 条目重叠去重：父条目剔除更精确的子条目子树，只把它的字节
                # 计入 excluded_bytes，不重复计量也不进入其内部。
                if ($excludes.Count -gt 0 -and $childKey -ne $rootKey -and (Test-HostCleanScanExcluded -Key $childKey -Excludes $excludes)) {
                    $excludeStat = Get-HostCleanSubtreeStat -Path $child.FullName -MaxEntries $MaxEntries -MaxDirectories $MaxDirectories -MaxSeconds $MaxSeconds
                    $stat.excluded_bytes += [long]$excludeStat.bytes
                    continue
                }
                if ($stat.directories -ge $MaxDirectories) {
                    $stat.undetermined = $true
                    $stat.reason = '目录数上限（' + $MaxDirectories + '）'
                    $breakOuter = $true
                    break
                }
                $visited[$childKey] = $true
                $stat.directories++
                $queue.Enqueue($child.FullName)
                continue
            }
            if ($stat.entries -ge $MaxEntries) {
                $stat.truncated = $true
                $stat.undetermined = $true
                $stat.reason = (Get-HostCleanEntryCapReason -CapName $CapName -Cap $MaxEntries)
                $breakOuter = $true
                break
            }
            $stat.entries++
            $stat.bytes += [long]$child.Length
            if ($null -eq $stat.max_last_write -or $child.LastWriteTime -gt $stat.max_last_write) {
                $stat.max_last_write = $child.LastWriteTime
            }
            if ($fileGate) {
                if ((($Now - $child.LastWriteTime).TotalDays) -ge $AgeDays) {
                    $stat.stale_files++
                    $stat.stale_bytes += [long]$child.Length
                } else {
                    $stat.fresh_files++
                }
            }
        }
        if ($breakOuter) { break }
    }

    return $stat
}

function Get-HostCleanEntryCapReason {
    param([string]$CapName, [int]$Cap)
    if ($CapName -eq 'subtree_cap') { return '条目数上限（' + $CapName + '=' + $Cap + '）' }
    return '文件数上限（' + $CapName + '=' + $Cap + '）'
}

function Test-HostCleanScanExcluded {
    param([string]$Key, [string[]]$Excludes = @())

    foreach ($ex in @($Excludes)) {
        if ([string]::IsNullOrWhiteSpace([string]$ex)) { continue }
        if ($Key -eq $ex -or $Key.StartsWith($ex + '\')) { return $true }
    }
    return $false
}

function Test-HostCleanAgeGate {
    param($MaxLastWrite, [datetime]$Now, [int]$AgeDays)

    if ($null -eq $MaxLastWrite) { return $false }
    $stamp = $MaxLastWrite
    if (-not ($stamp -is [datetime])) {
        $parsed = [datetime]::MinValue
        if (-not [datetime]::TryParse([string]$stamp, [ref]$parsed)) { return $false }
        $stamp = $parsed
    }
    return (($Now - $stamp).TotalDays -ge $AgeDays)
}

function Test-HostCleanScanUnderPath {
    param([string]$Target, [string]$Parent)

    if ([string]::IsNullOrWhiteSpace($Target) -or [string]::IsNullOrWhiteSpace($Parent)) { return $false }
    $t = [Environment]::ExpandEnvironmentVariables($Target).TrimEnd('\', '/').ToLowerInvariant()
    $p = [Environment]::ExpandEnvironmentVariables($Parent).TrimEnd('\', '/').ToLowerInvariant()
    if ($t -eq '' -or $p -eq '' -or $p -eq '-') { return $false }
    if ($t -eq $p) { return $true }
    return $t.StartsWith($p + '\')
}

function Get-HostCleanScanNumber {
    param([hashtable]$Config, [string]$Key, $Fallback)
    if ($null -eq $Config) { return $Fallback }
    if (-not $Config.ContainsKey($Key)) { return $Fallback }
    $value = $Config[$Key]
    if ($null -eq $value) { return $Fallback }
    return $value
}

function Invoke-HostCleanScan {
    param(
        [string]$Platform = 'windows',
        $Entries = @(),
        [hashtable]$Config = @{},
        [datetime]$Now = (Get-Date)
    )

    $scan = [pscustomobject]@{
        supported  = $true
        reason     = $null
        inventory  = @()
        candidates = @()
        skipped    = @()
        unknown    = @()
        totals     = [ordered]@{}
    }

    if ($Platform -ne 'windows') {
        $scan.supported = $false
        $scan.reason = '不支持的操作系统：' + $Platform + '（v1 仅 Windows）'
        return $scan
    }

    $ageDays = [int](Get-HostCleanScanNumber -Config $Config -Key 'AgeDays' -Fallback 14)
    $cap = [int](Get-HostCleanScanNumber -Config $Config -Key 'SubtreeCap' -Fallback 50000)
    $fileCap = [int](Get-HostCleanScanNumber -Config $Config -Key 'FileCap' -Fallback 200000)
    $seconds = [double](Get-HostCleanScanNumber -Config $Config -Key 'SubtreeSeconds' -Fallback 60)

    $inventory = New-Object System.Collections.ArrayList
    $candidates = New-Object System.Collections.ArrayList
    $skipped = New-Object System.Collections.ArrayList
    $declared = New-Object System.Collections.ArrayList
    $declaredItems = New-Object System.Collections.ArrayList
    $inScopeBytes = [long]0

    # 先算声明目标全集，再逐条目算排除集：父条目剔除更精确的子条目子树
    # （子条目优先），扫描与删除共用同一份排除集。
    # app 行的 target 是应用标识而非路径，不参与路径边界与排除集。
    foreach ($entry in @($Entries)) {
        if ($null -eq $entry) { continue }
        if ([string]$entry.mechanism -eq 'app-reclaim') { continue }
        $target = [string]$entry.target
        if ([string]::IsNullOrWhiteSpace($target) -or $target -eq '-') { continue }
        $normalized = (Expand-HostCleanPath -Path $target).TrimEnd('\', '/').ToLowerInvariant()
        [void]$declared.Add($normalized)
        [void]$declaredItems.Add([pscustomobject]@{ normalized = $normalized; original = $target })
    }

    foreach ($entry in @($Entries)) {
        if ($null -eq $entry) { continue }
        $target = [string]$entry.target
        if ([string]::IsNullOrWhiteSpace($target)) { continue }

        # app-reclaim 的目标是应用标识：无路径可测，直接进候选（候选集由适配器勘探）。
        if ([string]$entry.mechanism -eq 'app-reclaim') {
            [void]$candidates.Add([pscustomobject]@{
                    domain         = [string]$entry.domain
                    scope          = [string]$entry.scope
                    target         = $target
                    mechanism      = 'app-reclaim'
                    param          = [string]$entry.param
                    risk           = [string]$entry.risk
                    elevated       = [string]$entry.elevated
                    age_days       = [int]$ageDays
                    bytes          = [long]0
                    entries        = 0
                    max_last_write = $null
                    truncated      = $false
                    stale_files    = 0
                    stale_bytes    = [long]0
                    fresh_files    = 0
                    excluded_bytes = [long]0
                    excluded_paths = @()
                })
            continue
        }

        # special 的虚拟目标（如回收站）：无路径可测，直接进候选，由 special 实现判定存在性。
        if ($target -eq '-' -and [string]$entry.mechanism -eq 'special') {
            [void]$candidates.Add([pscustomobject]@{
                    domain         = [string]$entry.domain
                    scope          = [string]$entry.scope
                    target         = $target
                    mechanism      = 'special'
                    param          = [string]$entry.param
                    risk           = [string]$entry.risk
                    elevated       = [string]$entry.elevated
                    age_days       = $ageDays
                    bytes          = [long]0
                    entries        = 0
                    max_last_write = $null
                    truncated      = $false
                    stale_files    = 0
                    stale_bytes    = [long]0
                    fresh_files    = 0
                    excluded_bytes = [long]0
                    excluded_paths = @()
                })
            continue
        }

        $selfNormalized = (Expand-HostCleanPath -Path $target).TrimEnd('\', '/').ToLowerInvariant()
        $excludePaths = New-Object System.Collections.ArrayList
        foreach ($d in $declaredItems) {
            if ($d.normalized -eq $selfNormalized) { continue }
            if ($d.normalized.StartsWith($selfNormalized + '\')) { [void]$excludePaths.Add([string]$d.original) }
        }

        $mechanism = [string]$entry.mechanism
        $isFileSweep = ($mechanism -eq 'file-sweep')
        $effectiveAge = $ageDays
        $param = [string]$entry.param
        if (-not [string]::IsNullOrWhiteSpace($param) -and $param -ne '-') {
            $parsed = 0
            if ([int]::TryParse($param, [ref]$parsed) -and $parsed -gt 0) { $effectiveAge = $parsed }
        }

        $statArgs = @{
            Path           = $target
            MaxEntries     = $cap
            MaxDirectories = $cap
            MaxSeconds     = $seconds
            ExcludePaths   = @($excludePaths.ToArray())
            CapName        = 'subtree_cap'
        }
        if ($isFileSweep) {
            $statArgs.MaxEntries = $fileCap
            $statArgs.CapName = 'file_cap'
            $statArgs.AgeDays = $effectiveAge
            $statArgs.Now = $Now
        }
        $stat = Get-HostCleanSubtreeStat @statArgs
        if (-not $stat.exists) {
            [void]$skipped.Add([pscustomobject]@{
                    domain    = [string]$entry.domain
                    scope     = [string]$entry.scope
                    mechanism = $mechanism
                    target    = $target
                    reason    = '不存在（no-op）'
                })
            continue
        }

        # 遍历超限时字节 / 时间都不可信：记未判定，既不进候选也不进画像。
        if ($stat.undetermined) {
            [void]$skipped.Add([pscustomobject]@{
                    domain    = [string]$entry.domain
                    scope     = [string]$entry.scope
                    mechanism = $mechanism
                    target    = $target
                    reason    = '未判定（' + [string]$stat.reason + '）'
                })
            continue
        }

        [void]$inventory.Add([pscustomobject]@{
                domain         = [string]$entry.domain
                scope          = [string]$entry.scope
                target         = $target
                mechanism      = $mechanism
                risk           = [string]$entry.risk
                elevated       = [string]$entry.elevated
                bytes          = [long]$stat.bytes
                entries        = [int]$stat.entries
                max_last_write = $stat.max_last_write
                truncated      = [bool]$stat.truncated
                unreadable     = [int]$stat.unreadable
                stale_files    = [int]$stat.stale_files
                stale_bytes    = [long]$stat.stale_bytes
                fresh_files    = [int]$stat.fresh_files
                excluded_bytes = [long]$stat.excluded_bytes
                excluded_paths = @($excludePaths.ToArray())
            })
        $inScopeBytes += [long]$stat.bytes

        if ($isFileSweep) {
            # 逐文件判据的信号是「有可删文件」，不是整树是否活跃。
            if ($stat.stale_files -le 0) {
                $reasonText = '无可删文件（子树内无文件）'
                if ($stat.entries -gt 0) { $reasonText = '无可删文件（文件均未过年龄门）' }
                [void]$skipped.Add([pscustomobject]@{
                        domain    = [string]$entry.domain
                        scope     = [string]$entry.scope
                        mechanism = $mechanism
                        target    = $target
                        reason    = $reasonText
                    })
                continue
            }
        } else {
            if ($null -eq $stat.max_last_write) {
                [void]$skipped.Add([pscustomobject]@{
                        domain    = [string]$entry.domain
                        scope     = [string]$entry.scope
                        mechanism = $mechanism
                        target    = $target
                        reason    = '未判定（子树内无可判定文件）'
                    })
                continue
            }

            $gated = ($mechanism -eq 'age-sweep' -or $mechanism -eq 'admin-gated')
            if ($gated) {
                if (-not (Test-HostCleanAgeGate -MaxLastWrite $stat.max_last_write -Now $Now -AgeDays $effectiveAge)) {
                    [void]$skipped.Add([pscustomobject]@{
                            domain    = [string]$entry.domain
                            scope     = [string]$entry.scope
                            mechanism = $mechanism
                            target    = $target
                            reason    = '活跃（子树内有近期写入，未过年龄门）'
                        })
                    continue
                }
            }
        }

        [void]$candidates.Add([pscustomobject]@{
                domain         = [string]$entry.domain
                scope          = [string]$entry.scope
                target         = $target
                mechanism      = $mechanism
                param          = [string]$entry.param
                risk           = [string]$entry.risk
                elevated       = [string]$entry.elevated
                age_days       = $effectiveAge
                bytes          = [long]$stat.bytes
                entries        = [int]$stat.entries
                max_last_write = $stat.max_last_write
                truncated      = [bool]$stat.truncated
                stale_files    = [int]$stat.stale_files
                stale_bytes    = [long]$stat.stale_bytes
                fresh_files    = [int]$stat.fresh_files
                excluded_bytes = [long]$stat.excluded_bytes
                excluded_paths = @($excludePaths.ToArray())
            })
    }

    $unknownRoots = @(Get-HostCleanScanNumber -Config $Config -Key 'UnknownRoots' -Fallback @())
    $minBytes = [long](Get-HostCleanScanNumber -Config $Config -Key 'UnknownMinBytes' -Fallback 209715200)
    $scanDepth = [int](Get-HostCleanScanNumber -Config $Config -Key 'ScanDepth' -Fallback 2)

    $unknown = New-Object System.Collections.ArrayList
    foreach ($rootPath in $unknownRoots) {
        if ([string]::IsNullOrWhiteSpace([string]$rootPath)) { continue }
        if (-not (Test-Path -LiteralPath $rootPath)) { continue }
        $queue = New-Object System.Collections.Queue
        $queue.Enqueue([pscustomobject]@{ path = [string]$rootPath; depth = 0 })
        while ($queue.Count -gt 0) {
            $node = $queue.Dequeue()
            $children = @(Get-ChildItem -LiteralPath $node.path -Force -Directory -ErrorAction SilentlyContinue)
            foreach ($child in $children) {
                if ($null -eq $child) { continue }
                $childDepth = $node.depth + 1
                $stat = Get-HostCleanSubtreeStat -Path $child.FullName -MaxEntries $cap -MaxDirectories $cap -MaxSeconds $seconds
                $isDeclared = $false
                foreach ($d in $declared) {
                    if (Test-HostCleanScanUnderPath -Target $child.FullName -Parent $d) { $isDeclared = $true; break }
                    # 该目录内部还有已声明目标 → 属于「部分已声明」，不进未知发现，
                    # 避免产出「把整个父目录纳入删除边界」的高风险建议。
                    if (Test-HostCleanScanUnderPath -Target $d -Parent $child.FullName) { $isDeclared = $true; break }
                }
                if (-not $isDeclared -and -not $stat.undetermined -and $stat.bytes -ge $minBytes) {
                    [void]$unknown.Add([pscustomobject]@{
                            path     = $child.FullName
                            bytes    = [long]$stat.bytes
                            entries  = [int]$stat.entries
                            depth    = [int]$childDepth
                            declared = $false
                        })
                }
                if ($childDepth -lt $scanDepth) {
                    $queue.Enqueue([pscustomobject]@{ path = $child.FullName; depth = $childDepth })
                }
            }
        }
    }

    $scan.inventory = $inventory.ToArray()
    $scan.candidates = $candidates.ToArray()
    $scan.skipped = $skipped.ToArray()
    $scan.unknown = $unknown.ToArray()
    $scan.totals = [ordered]@{
        declared_targets = $declared.Count
        inventory_items  = $inventory.Count
        in_scope_bytes   = $inScopeBytes
        candidates       = $candidates.Count
        skipped          = $skipped.Count
        unknown          = $unknown.Count
    }
    return $scan
}
