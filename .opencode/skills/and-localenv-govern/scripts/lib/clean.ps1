# ================================================================
# @component: and-localenv-govern/scripts/lib/clean
# @desc:      清理执行（clean）——门判定、逐目标复验、deny-list 地板、
#              边界校验、删除容错记账、report-only 短路。
#              只处理已过 scan 的候选；边界与地板在删除时刻再次强制。
# @type:      impl
# ================================================================

if (-not (Get-Command Get-HostCleanSubtreeStat -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'scan.ps1')
}
if (-not (Get-Command Invoke-HostCleanAppReclaim -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'app.ps1')
}

function Expand-HostCleanCleanPath {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return '' }
    if ($Path -eq '-') { return '-' }
    return [Environment]::ExpandEnvironmentVariables($Path)
}

function ConvertTo-HostCleanComparePath {
    param([string]$Path)
    $expanded = Expand-HostCleanCleanPath -Path $Path
    if ([string]::IsNullOrWhiteSpace($expanded)) { return '' }
    if ($expanded -ne '-' -and $expanded -notmatch '[*?]') {
        $item = Get-Item -LiteralPath $expanded -Force -ErrorAction SilentlyContinue
        if ($null -ne $item) { $expanded = $item.FullName }
    }
    return $expanded.TrimEnd('\', '/').ToLowerInvariant()
}

function Test-HostCleanUnderPath {
    param([string]$Target, [string]$Parent)

    $t = ConvertTo-HostCleanComparePath -Path $Target
    $p = ConvertTo-HostCleanComparePath -Path $Parent
    if ($t -eq '' -or $p -eq '') { return $false }
    if ($t -eq $p) { return $true }
    if ($p -eq '-') { return $false }
    return $t.StartsWith($p + '\')
}

function Test-HostCleanDenied {
    param($Target, $DenyList)

    foreach ($d in @($DenyList)) {
        if ([string]::IsNullOrWhiteSpace([string]$d)) { continue }
        if (Test-HostCleanUnderPath -Target $Target -Parent ([string]$d)) { return $true }
    }
    return $false
}

function Test-HostCleanInBoundary {
    param($Target, $Boundary)

    foreach ($b in @($Boundary)) {
        if ([string]::IsNullOrWhiteSpace([string]$b)) { continue }
        if (Test-HostCleanUnderPath -Target $Target -Parent ([string]$b)) { return $true }
    }
    return $false
}

function Get-HostCleanEffectiveAge {
    param($Candidate, [int]$Fallback)

    $param = [string]$Candidate.param
    if (-not [string]::IsNullOrWhiteSpace($param) -and $param -ne '-') {
        $parsed = 0
        if ([int]::TryParse($param, [ref]$parsed) -and $parsed -gt 0) { return $parsed }
    }
    return $Fallback
}

function Test-HostCleanExcludedPath {
    param([string]$Path, [string[]]$ExcludePaths = @())

    if (@($ExcludePaths).Count -eq 0) { return $false }
    $p = ConvertTo-HostCleanComparePath -Path $Path
    if ([string]::IsNullOrWhiteSpace($p)) { return $false }
    foreach ($ex in @($ExcludePaths)) {
        $e = ConvertTo-HostCleanComparePath -Path ([string]$ex)
        if ([string]::IsNullOrWhiteSpace($e)) { continue }
        if ($p -eq $e -or $p.StartsWith($e + '\')) { return $true }
    }
    return $false
}

function Remove-HostCleanFile {
    param([string]$Path)

    # PowerShell 5.1 的长路径支持不完整：超过 MAX_PATH 时改用扩展长度前缀，
    # 否则深层嵌套文件会长期记成 failed。
    if ($Path.Length -ge 260 -and -not $Path.StartsWith('\\?\')) {
        [IO.File]::Delete('\\?\' + $Path)
        return
    }
    Remove-Item -LiteralPath $Path -Force -ErrorAction Stop
}

function Get-HostCleanFileSweepStat {
    param(
        [string]$Path,
        [int]$AgeDays,
        [datetime]$Now,
        [string[]]$ExcludePaths = @(),
        [int]$MaxFiles = 200000,
        [int]$MaxDirectories = 50000,
        [double]$MaxSeconds = 60
    )

    # 只计数、不驻留清单：先确认整目录的文件量在 file_cap 之内，再交给
    # 删除遍历。超限即未判定并整体保留，不以不完整统计作为删除依据。
    $stat = [pscustomobject]@{
        exists       = $false
        files        = 0
        stale_files  = 0
        undetermined = $false
        reason       = ''
    }

    if ([string]::IsNullOrWhiteSpace($Path) -or $Path -eq '-') { return $stat }
    if (-not (Test-Path -LiteralPath $Path)) { return $stat }
    $stat.exists = $true

    $rootItem = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($null -eq $rootItem) {
        $stat.undetermined = $true
        $stat.reason = '目标不可读'
        return $stat
    }

    if (-not $rootItem.PSIsContainer) {
        $stat.files = 1
        if ((($Now - $rootItem.LastWriteTime).TotalDays) -ge $AgeDays) { $stat.stale_files = 1 }
        return $stat
    }

    $watch = [Diagnostics.Stopwatch]::StartNew()
    $visited = @{}
    $visited[(Resolve-HostCleanVisitKey -Path $Path)] = $true
    $directoryCount = 1
    $queue = New-Object System.Collections.Queue
    $queue.Enqueue($Path)
    while ($queue.Count -gt 0) {
        if ($MaxSeconds -gt 0 -and $watch.Elapsed.TotalSeconds -ge $MaxSeconds) {
            $stat.undetermined = $true
            $stat.reason = '墙钟上限（' + $MaxSeconds + ' 秒）'
            break
        }
        $dir = $queue.Dequeue()
        $children = @(Get-ChildItem -LiteralPath $dir -Force -ErrorAction SilentlyContinue)
        if ($children.Count -eq 0) { continue }
        $breakOuter = $false
        foreach ($child in $children) {
            if ($null -eq $child) { continue }
            if ($child.PSIsContainer) {
                if ([bool]($child.Attributes -band [IO.FileAttributes]::ReparsePoint)) { continue }
                $childKey = Resolve-HostCleanVisitKey -Path $child.FullName
                if ($visited.ContainsKey($childKey)) { continue }
                if (Test-HostCleanExcludedPath -Path $child.FullName -ExcludePaths $ExcludePaths) { continue }
                if ($directoryCount -ge $MaxDirectories) {
                    $stat.undetermined = $true
                    $stat.reason = '目录数上限（' + $MaxDirectories + '）'
                    $breakOuter = $true
                    break
                }
                $visited[$childKey] = $true
                $directoryCount++
                $queue.Enqueue($child.FullName)
                continue
            }
            if ($stat.files -ge $MaxFiles) {
                $stat.undetermined = $true
                $stat.reason = '文件数上限（file_cap=' + $MaxFiles + '）'
                $breakOuter = $true
                break
            }
            $stat.files++
            if ([bool]($child.Attributes -band [IO.FileAttributes]::ReparsePoint)) { continue }
            if ((($Now - $child.LastWriteTime).TotalDays) -ge $AgeDays) { $stat.stale_files++ }
        }
        if ($breakOuter) { break }
    }

    return $stat
}

function Invoke-HostCleanFileSweep {
    param(
        [string]$Target,
        [int]$AgeDays,
        [datetime]$Now,
        [string[]]$ExcludePaths = @(),
        [string[]]$DenyList = @(),
        [int]$MaxFiles = 200000,
        [int]$MaxDirectories = 50000,
        [double]$MaxSeconds = 60
    )

    $result = [pscustomobject]@{
        files_deleted   = 0
        files_retained  = 0
        files_failed    = 0
        reclaimed_bytes = [long]0
        status          = 'retained'
        reason          = ''
    }

    if ([string]::IsNullOrWhiteSpace($Target) -or $Target -eq '-') {
        $result.reason = '不存在（no-op）'
        return $result
    }
    if (-not (Test-Path -LiteralPath $Target)) {
        $result.reason = '不存在（no-op）'
        return $result
    }

    $rootItem = Get-Item -LiteralPath $Target -Force -ErrorAction SilentlyContinue
    if ($null -eq $rootItem) {
        $result.status = 'failed'
        $result.reason = '目标不可读（no-op）'
        return $result
    }
    if ([bool]($rootItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        $result.status = 'retained'
        $result.reason = '目标是重解析点（不进入，避免跨卷删除）'
        return $result
    }

    $countStat = Get-HostCleanFileSweepStat -Path $Target -AgeDays $AgeDays -Now $Now `
        -ExcludePaths $ExcludePaths -MaxFiles $MaxFiles -MaxDirectories $MaxDirectories -MaxSeconds $MaxSeconds
    if ($countStat.undetermined) {
        $result.status = 'retained'
        $result.files_retained = [int]$countStat.files
        $result.reason = '未判定（' + [string]$countStat.reason + '），整体保留'
        return $result
    }
    if ($countStat.stale_files -le 0) {
        $result.status = 'retained'
        $result.files_retained = [int]$countStat.files
        if ($countStat.files -le 0) {
            $result.reason = '无可删文件（子树内无文件）'
        } else {
            $result.reason = '无可删文件（删前复验均未过年龄门）'
        }
        return $result
    }

    $watch = [Diagnostics.Stopwatch]::StartNew()
    $visited = @{}
    $visited[(Resolve-HostCleanVisitKey -Path $Target)] = $true
    $fileCount = 0
    $directoryCount = 1
    $stopped = ''
    $lastError = ''
    $queue = New-Object System.Collections.Queue
    $queue.Enqueue($Target)
    if (-not $rootItem.PSIsContainer) {
        # 单文件目标按一个文件处理（不删父目录）。
        $queue.Clear()
        if (-not (Test-HostCleanDenied -Target $rootItem.FullName -DenyList $DenyList) -and
            (($Now - $rootItem.LastWriteTime).TotalDays -ge $AgeDays) -and
            -not [bool]($rootItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            try {
                Remove-HostCleanFile -Path $rootItem.FullName
                $result.files_deleted++
                $result.reclaimed_bytes += [long]$rootItem.Length
            } catch {
                $result.files_failed++
                $lastError = $_.Exception.Message
            }
        } else {
            $result.files_retained++
        }
        $fileCount = $result.files_deleted + $result.files_retained + $result.files_failed
    }

    while ($queue.Count -gt 0) {
        if ($MaxSeconds -gt 0 -and $watch.Elapsed.TotalSeconds -ge $MaxSeconds) {
            $stopped = '墙钟上限'
            break
        }
        $dir = $queue.Dequeue()
        $children = @(Get-ChildItem -LiteralPath $dir -Force -ErrorAction SilentlyContinue)
        if ($children.Count -eq 0) { continue }
        $breakOuter = $false
        foreach ($child in $children) {
            if ($null -eq $child) { continue }

            if ($child.PSIsContainer) {
                # 只删文件、不删目录；Junction / SymbolicLink 一律不进入，
                # 否则一次清理可能跨卷删除。
                if ([bool]($child.Attributes -band [IO.FileAttributes]::ReparsePoint)) { continue }
                $childKey = Resolve-HostCleanVisitKey -Path $child.FullName
                if ($visited.ContainsKey($childKey)) { continue }
                if (Test-HostCleanExcludedPath -Path $child.FullName -ExcludePaths $ExcludePaths) { continue }
                if ($directoryCount -ge $MaxDirectories) {
                    $stopped = '目录数上限'
                    $breakOuter = $true
                    break
                }
                $visited[$childKey] = $true
                $directoryCount++
                $queue.Enqueue($child.FullName)
                continue
            }

            if ($fileCount -ge $MaxFiles) {
                $stopped = '文件数上限'
                $breakOuter = $true
                break
            }
            $fileCount++
            # 重解析点文件（符号链接）同样不删，按保留记账，保证三计数不漏项。
            if ([bool]($child.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                $result.files_retained++
                continue
            }

            $stale = (($Now - $child.LastWriteTime).TotalDays -ge $AgeDays)
            if (-not $stale) {
                $result.files_retained++
                continue
            }
            if (Test-HostCleanDenied -Target $child.FullName -DenyList $DenyList) {
                $result.files_retained++
                continue
            }
            try {
                Remove-HostCleanFile -Path $child.FullName
                $result.files_deleted++
                $result.reclaimed_bytes += [long]$child.Length
            } catch {
                $result.files_failed++
                $lastError = $_.Exception.Message
            }
        }
        if ($breakOuter) { break }
    }

    $reasonParts = @()
    if ($stopped -ne '') { $reasonParts += ('触达' + $stopped) }
    if ($lastError -ne '') { $reasonParts += ('删除失败：' + $lastError) }

    # 触达上限（墙钟 / 目录数 / 文件数）代表「还有未处理的部分」：此时即便
    # 保留与失败都为 0，也不能记 deleted——那会把「删了 55%、剩 45% 没碰」
    # 读成全部完成。
    $incomplete = $stopped -ne ''
    if ($result.files_deleted -gt 0 -and ($result.files_retained -gt 0 -or $result.files_failed -gt 0 -or $incomplete)) {
        $result.status = 'partial'
        $reasonParts = @('部分删除：成功 ' + $result.files_deleted + ' 个，保留 ' + $result.files_retained + ' 个（未过年龄门或命中地板），失败 ' + $result.files_failed + ' 个') + $reasonParts
    } elseif ($result.files_deleted -gt 0) {
        $result.status = 'deleted'
    } elseif ($result.files_failed -gt 0) {
        $result.status = 'failed'
        if ($lastError -eq '') { $reasonParts = @('删除失败') }
    } else {
        $result.status = 'retained'
        if ($reasonParts.Count -eq 0) { $reasonParts = @('无可删文件（删前复验均未过年龄门）') }
    }
    $result.reason = ($reasonParts -join '；')
    return $result
}

function Invoke-HostCleanOfficialCommand {
    param([string]$Command, [scriptblock]$CommandRunner)

    if ([string]::IsNullOrWhiteSpace($Command)) { throw '官方命令为空' }
    if ($null -ne $CommandRunner) {
        $output = & $CommandRunner $Command
        if ($null -ne $output -and [int]$output -ne 0) { throw ('官方命令退出码 ' + [int]$output) }
        return
    }
    $global:LASTEXITCODE = 0
    & cmd.exe /c $Command 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw ('官方命令退出码 ' + $LASTEXITCODE) }
}

function Invoke-HostCleanClean {
    param(
        $Candidates = @(),
        $Boundary = @(),
        [hashtable]$Config = @{},
        [datetime]$Now = (Get-Date),
        [string]$Action = 'clean',
        [string]$Profile = 'apply',
        [bool]$Elevated = $false,
        [bool]$HighRisk = $false,
        [string]$RollbackDir = '',
        [string]$AppAdapterRoot = '',
        [scriptblock]$Remover = $null,
        [scriptblock]$CommandRunner = $null,
        [scriptblock]$SpecialRunner = $null
    )

    # 动作门：清理执行器只处理 clean。migrate 走独立执行器；这里必须硬拦截，
    # 否则动作选错会把「搬移」静默执行成「删除」。
    if ([string]$Action -ne 'clean') {
        $blocked = New-Object System.Collections.ArrayList
        foreach ($cand in @($Candidates)) {
            if ($null -eq $cand) { continue }
            [void]$blocked.Add([pscustomobject]@{
                    domain          = [string]$cand.domain
                    scope           = [string]$cand.scope
                    target          = [string]$cand.target
                    mechanism       = [string]$cand.mechanism
                    param           = [string]$cand.param
                    risk            = [string]$cand.risk
                    status          = 'skipped'
                    reason          = '动作门：当前动作 non-clean，清理执行器不执行删除'
                    reclaimed_bytes = [long]0
                })
        }
        return [pscustomobject]@{
            actions = $blocked.ToArray()
            totals  = [ordered]@{ deleted = 0; partial = 0; retained = 0; skipped = $blocked.Count; failed = 0; reclaimed_bytes = [long]0; files_deleted = 0; files_retained = 0; files_failed = 0 }
        }
    }

    if ($null -eq $Remover) {
        $Remover = { param($Path) Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction Stop }
    }
    if ($null -eq $SpecialRunner -and (Get-Command Invoke-HostCleanSpecial -ErrorAction SilentlyContinue)) {
        $specialElevated = $Elevated
        $specialHighRisk = $HighRisk
        $SpecialRunner = {
            param($Id, $Target)
            Invoke-HostCleanSpecial -Id $Id -Target $Target -Elevated $specialElevated -HighRisk $specialHighRisk
        }
    }

    $ageDays = 14
    if ($null -ne $Config -and $Config.ContainsKey('AgeDays')) { $ageDays = [int]$Config['AgeDays'] }
    $cap = 50000
    if ($null -ne $Config -and $Config.ContainsKey('SubtreeCap')) { $cap = [int]$Config['SubtreeCap'] }
    $fileCap = 200000
    if ($null -ne $Config -and $Config.ContainsKey('FileCap')) { $fileCap = [int]$Config['FileCap'] }
    $seconds = 60
    if ($null -ne $Config -and $Config.ContainsKey('SubtreeSeconds')) { $seconds = [double]$Config['SubtreeSeconds'] }
    $denyList = @()
    if ($null -ne $Config -and $Config.ContainsKey('DenyList')) { $denyList = @($Config['DenyList']) }

    $actions = New-Object System.Collections.ArrayList
    $totals = [ordered]@{ deleted = 0; partial = 0; retained = 0; skipped = 0; failed = 0; reclaimed_bytes = [long]0; files_deleted = 0; files_retained = 0; files_failed = 0 }

    foreach ($cand in @($Candidates)) {
        if ($null -eq $cand) { continue }

        $target = [string]$cand.target
        $mechanism = [string]$cand.mechanism
        $excludePaths = @()
        if ($null -ne $cand.PSObject.Properties['excluded_paths']) { $excludePaths = @($cand.excluded_paths) }
        $itemAction = [pscustomobject]@{
            domain          = [string]$cand.domain
            target          = $target
            mechanism       = $mechanism
            param           = [string]$cand.param
            risk            = [string]$cand.risk
            status          = 'skipped'
            reason          = ''
            reclaimed_bytes = [long]0
            files_deleted   = 0
            files_retained  = 0
            files_failed    = 0
            excluded_paths  = @($excludePaths)
            candidates      = 0
            skipped         = 0
            failed          = 0
            rollback_path   = ''
            app             = $null
        }

        if ($mechanism -eq 'app-reclaim') {
            # 应用标识不是路径：边界 / deny-list / 系统域裸删三道门不适用；
            # 提权由 catalog 强制 elevated=no，风险档门仍然生效。
            if ([string]$cand.risk -eq 'high' -and -not $HighRisk) {
                $itemAction.reason = '高风险档默认只建议（high_risk 未开启）'
            } else {
                $appRun = Invoke-HostCleanAppReclaim -Candidate $cand -Config $Config -Now $Now `
                    -Profile $Profile -RollbackDir $RollbackDir -AdapterRoot $AppAdapterRoot
                if ($null -ne $appRun) {
                    $itemAction.status = [string]$appRun.status
                    $itemAction.reason = [string]$appRun.reason
                    $itemAction.reclaimed_bytes = [long]$appRun.reclaimed_bytes
                    $itemAction.candidates = [int]$appRun.candidates
                    $itemAction.skipped = [int]$appRun.skipped
                    $itemAction.failed = [int]$appRun.failed
                    $itemAction.rollback_path = [string]$appRun.rollback_path
                    $itemAction.app = $appRun.app
                } else {
                    $itemAction.status = 'failed'
                    $itemAction.reason = '应用回收未返回结果'
                }
            }
        } else {
            $gate = 'ok'
            if ($Profile -eq 'report-only') {
                $gate = 'report-only'
            } elseif (-not (Test-HostCleanInBoundary -Target $target -Boundary $Boundary)) {
                $gate = 'outside'
            } elseif (Test-HostCleanDenied -Target $target -DenyList $denyList) {
                $gate = 'denied'
            } elseif (($mechanism -eq 'age-sweep' -or $mechanism -eq 'file-sweep') -and [string]$cand.domain -eq 'system') {
                $gate = 'system-bare'
            } elseif ([string]$cand.risk -eq 'high' -and -not $HighRisk) {
                $gate = 'high'
            } elseif ([string]$cand.elevated -eq 'yes' -and -not $Elevated) {
                $gate = 'no-elevation'
            }

            if ($gate -eq 'report-only') {
                $itemAction.status = 'retained'
                $itemAction.reason = '只读档（report-only）不执行删除'
            } elseif ($gate -eq 'outside') {
                $itemAction.reason = '边界外（不在声明边界内），仅报告'
            } elseif ($gate -eq 'denied') {
                $itemAction.reason = 'deny-list 命中，强制跳过'
            } elseif ($gate -eq 'system-bare') {
                $itemAction.reason = '系统域禁裸删（' + $mechanism + ' 不适用于系统域）'
            } elseif ($gate -eq 'high') {
                $itemAction.reason = '高风险档默认只建议（high_risk 未开启）'
            } elseif ($gate -eq 'no-elevation') {
                $itemAction.reason = '无管理员权限，降级为只报告'
            } else {
                $gated = ($mechanism -eq 'age-sweep' -or $mechanism -eq 'admin-gated')

                if ($gated) {
                    $effectiveAge = Get-HostCleanEffectiveAge -Candidate $cand -Fallback $ageDays
                    $stat = Get-HostCleanSubtreeStat -Path $target -MaxEntries $cap -ExcludePaths $excludePaths
                    if (-not $stat.exists) {
                        $itemAction.reason = '不存在（no-op）'
                    } elseif ($stat.undetermined) {
                        $itemAction.reason = '未判定（' + [string]$stat.reason + '），复验保留'
                    } elseif ($null -eq $stat.max_last_write) {
                        $itemAction.reason = '未判定（子树内无可判定文件），复验保留'
                    } elseif (-not (Test-HostCleanAgeGate -MaxLastWrite $stat.max_last_write -Now $Now -AgeDays $effectiveAge)) {
                        $itemAction.status = 'retained'
                        $itemAction.reason = '活跃（删前复验未过年龄门）'
                    } else {
                        try {
                            if (@($excludePaths).Count -gt 0) {
                                # 父条目剔除子条目子树：逐顶层子项删除，目标目录与
                                # 被排除的更精确声明保留。
                                foreach ($child in @(Get-ChildItem -LiteralPath $target -Force -ErrorAction SilentlyContinue)) {
                                    if ($null -eq $child) { continue }
                                    if (Test-HostCleanExcludedPath -Path $child.FullName -ExcludePaths $excludePaths) { continue }
                                    & $Remover $child.FullName
                                }
                            } else {
                                & $Remover $target
                            }
                            $itemAction.status = 'deleted'
                            $itemAction.reclaimed_bytes = [long]$stat.bytes
                        } catch {
                            $itemAction.status = 'failed'
                            $itemAction.reason = '删除失败：' + $_.Exception.Message
                        }
                    }
                } elseif ($mechanism -eq 'file-sweep') {
                    $effectiveAge = Get-HostCleanEffectiveAge -Candidate $cand -Fallback $ageDays
                    $sweep = Invoke-HostCleanFileSweep -Target $target -AgeDays $effectiveAge -Now $Now `
                        -ExcludePaths $excludePaths -DenyList $denyList `
                        -MaxFiles $fileCap -MaxDirectories $cap -MaxSeconds $seconds
                    $itemAction.status = [string]$sweep.status
                    $itemAction.reason = [string]$sweep.reason
                    $itemAction.reclaimed_bytes = [long]$sweep.reclaimed_bytes
                    $itemAction.files_deleted = [int]$sweep.files_deleted
                    $itemAction.files_retained = [int]$sweep.files_retained
                    $itemAction.files_failed = [int]$sweep.files_failed
                } elseif ($mechanism -eq 'official-cmd') {
                    $before = Get-HostCleanSubtreeStat -Path $target -MaxEntries $cap
                    try {
                        Invoke-HostCleanOfficialCommand -Command ([string]$cand.param) -CommandRunner $CommandRunner
                        $after = Get-HostCleanSubtreeStat -Path $target -MaxEntries $cap
                        $itemAction.status = 'deleted'
                        $itemAction.reclaimed_bytes = [long][Math]::Max(0, ($before.bytes - $after.bytes))
                    } catch {
                        $itemAction.status = 'failed'
                        $itemAction.reason = '官方命令失败：' + $_.Exception.Message
                    }
                } elseif ($mechanism -eq 'special') {
                    if ($null -ne $SpecialRunner) {
                        try {
                            $special = & $SpecialRunner ([string]$cand.param) $target
                            if ($null -ne $special -and $special.ok) {
                                $itemAction.status = 'deleted'
                                $itemAction.reclaimed_bytes = [long]$special.reclaimed_bytes
                            } elseif ($null -ne $special) {
                                # 执行器可显式标 skipped（声明只报告 / 虚拟对象 no-op）或 failed（执行失败）；
                                # 未标注时按 skipped 处理，保持「只报机制」的既有语义。
                                $specialStatus = [string]$special.status
                                if ([string]::IsNullOrWhiteSpace($specialStatus)) { $specialStatus = 'skipped' }
                                $itemAction.status = $specialStatus
                                $itemAction.reason = [string]$special.reason
                            } else {
                                $itemAction.status = 'failed'
                                $itemAction.reason = '特殊机制未返回结果'
                            }
                        } catch {
                            $itemAction.status = 'failed'
                            $itemAction.reason = '特殊机制失败：' + $_.Exception.Message
                        }
                    } else {
                        $itemAction.reason = '特殊机制未接入执行器（special runner 缺失）'
                    }
                } else {
                    $itemAction.reason = '机制不在执行闭集：' + $mechanism
                }
            }
        }

        switch ($itemAction.status) {
            'deleted' { $totals.deleted++ }
            'partial' { $totals.partial++ }
            'retained' { $totals.retained++ }
            'failed' { $totals.failed++ }
            default { $totals.skipped++ }
        }
        $totals.reclaimed_bytes += [long]$itemAction.reclaimed_bytes
        $totals.files_deleted += [int]$itemAction.files_deleted
        $totals.files_retained += [int]$itemAction.files_retained
        $totals.files_failed += [int]$itemAction.files_failed
        [void]$actions.Add($itemAction)
    }

    return [pscustomobject]@{
        actions = $actions.ToArray()
        totals  = $totals
    }
}
