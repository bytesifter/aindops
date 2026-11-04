# ================================================================
# @component: and-localenv-govern/scripts/lib/report
# @desc:      证据产物——result.json + Markdown 报告、单行追加账本、
#              建议箱（五类信号 + 证据字段 + 上限 + 观察中降级）。
#              建议箱只写不回灌：清理判定不读建议。
# @type:      impl
# ================================================================

if (-not (Get-Command ConvertTo-HostCleanJson -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'json.ps1')
}
if (-not (Get-Command Get-HostCleanProbeRouteNames -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'probe.ps1')
}

# 写入侧只允许当前标识；旧标识仅读取兼容（更早两代账本行仍要读得回，[禁止] 回写）。
$script:HostCleanLedgerSchema = 'and-localenv-govern/ledger/1'
$script:HostCleanSuggestionSchema = 'and-localenv-govern/suggestions/1'
$script:HostCleanLegacySchemas = @(
    'and-' + 'host-govern' + '/ledger/1'   # 中间代（本次改名前的标识）
    'and-' + 'host-clean' + '/ledger/1'    # 最早一代（add-host-clean-skill 时期，历史账本中仍有 1 行）
)

function Get-HostGovernResultSection {
    param($Result)
    $action = [string]$Result.action
    if ([string]::IsNullOrWhiteSpace($action)) { $action = 'clean' }
    return $Result[$action]
}

function Get-HostGovernActionSections {
    param([string]$Action)
    if ($Action -eq 'migrate') {
        return @(
            @{ title = '已迁移'; status = 'migrated' },
            @{ title = '保留项及原因'; status = 'retained' },
            @{ title = '跳过'; status = 'skipped' },
            @{ title = '已回滚'; status = 'rolled_back' },
            @{ title = '失败'; status = 'failed' }
        )
    }
    return @(
        @{ title = '删除项'; status = 'deleted' },
        @{ title = '部分删除'; status = 'partial' },
        @{ title = '保留项及原因'; status = 'retained' },
        @{ title = '跳过'; status = 'skipped' },
        @{ title = '失败'; status = 'failed' }
    )
}

function Read-HostCleanLedger {
    param([string]$Path)

    $records = New-Object System.Collections.ArrayList
    if (-not (Test-Path -LiteralPath $Path)) { return $records.ToArray() }
    foreach ($line in (Get-Content -LiteralPath $Path -Encoding UTF8)) {
        if ([string]::IsNullOrWhiteSpace($line)) { continue }
        try {
            $record = $line | ConvertFrom-Json
            $schema = [string]$record.schema
            $legacy = ($script:HostCleanLegacySchemas -contains $schema)
            $record | Add-Member -NotePropertyName 'legacy' -NotePropertyValue $legacy -Force
            [void]$records.Add($record)
        } catch { }
    }
    return $records.ToArray()
}

function Add-HostCleanLedgerLine {
    param([string]$Path, $Record)

    $parent = Split-Path -Parent $Path
    if ($parent -and -not (Test-Path -LiteralPath $parent)) {
        [void](New-Item -ItemType Directory -Path $parent -Force)
    }
    $text = ConvertTo-HostCleanJson -InputObject $Record
    [IO.File]::AppendAllText($Path, $text + "`n", (New-Object System.Text.UTF8Encoding($false)))
}

function New-HostCleanSuggestion {
    param(
        [string]$Kind,
        [string]$Target,
        [string]$Title,
        [string]$Recommendation,
        [int]$Occurrences,
        [long]$TotalBytes,
        [string]$LastSeen
    )

    $confidence = 'low'
    if ($Occurrences -ge 2) { $confidence = 'high' }
    $status = 'observing'
    if ($confidence -eq 'high') { $status = 'open' }

    return [pscustomobject]@{
        kind           = $Kind
        target         = $Target
        title          = $Title
        recommendation = $Recommendation
        confidence     = $confidence
        status         = $status
        evidence       = [ordered]@{
            occurrences = [int]$Occurrences
            total_bytes = [long]$TotalBytes
            last_seen   = $LastSeen
        }
    }
}

function Get-HostCleanTargetHistory {
    param($History)

    $byTarget = @{}
    foreach ($record in @($History)) {
        if ($null -eq $record) { continue }
        $ts = [string]$record.ts
        foreach ($action in @($record.actions)) {
            if ($null -eq $action) { continue }
            $target = [string]$action.target
            if ([string]::IsNullOrWhiteSpace($target)) { continue }
            if (-not $byTarget.ContainsKey($target)) {
                $byTarget[$target] = New-Object System.Collections.ArrayList
            }
            [void]$byTarget[$target].Add([pscustomobject]@{
                    ts        = $ts
                    status    = [string]$action.status
                    reason    = [string]$action.reason
                    reclaimed = [long]$action.reclaimed_bytes
                    bytes     = [long]$action.bytes
                })
        }
    }
    return $byTarget
}

function Get-HostCleanSuggestionDecisions {
    param([string]$Path)

    # 人工裁决只读回灌：promoted / dismissed 由人在 suggestions.json 里写，
    # 运行期重算时按 (kind, target) 继承，[禁止] 自动生成或改写这两种状态。
    $decisions = @{}
    if ([string]::IsNullOrWhiteSpace($Path)) { return $decisions }
    if (-not (Test-Path -LiteralPath $Path)) { return $decisions }
    try {
        $doc = Get-Content -LiteralPath $Path -Raw -Encoding UTF8 | ConvertFrom-Json
    } catch {
        return $decisions
    }
    foreach ($item in @($doc.items)) {
        if ($null -eq $item) { continue }
        $status = [string]$item.status
        if ($status -ne 'promoted' -and $status -ne 'dismissed') { continue }
        $key = [string]$item.kind + '|' + [string]$item.target
        $decisions[$key] = [pscustomobject]@{
            status       = $status
            pointer      = [string]$item.pointer
            reason       = [string]$item.reason
            review_after = [string]$item.review_after
        }
    }
    return $decisions
}

function Get-HostCleanSuggestions {
    param($History, $Result, [int]$MaxSuggestions = 5, $Decisions = $null)

    $items = New-Object System.Collections.ArrayList
    $historyList = @($History)

    $unknownKey = @{}
    foreach ($record in $historyList) {
        foreach ($u in @($record.unknown)) {
            if ($null -eq $u) { continue }
            $p = [string]$u.path
            if ([string]::IsNullOrWhiteSpace($p)) { continue }
            if (-not $unknownKey.ContainsKey($p)) { $unknownKey[$p] = New-Object System.Collections.ArrayList }
            [void]$unknownKey[$p].Add([pscustomobject]@{ ts = [string]$record.ts; bytes = [long]$u.bytes })
        }
    }
    foreach ($path in $unknownKey.Keys) {
        $runs = @($unknownKey[$path])
        $total = [long]0
        foreach ($r in $runs) { $total += [long]$r.bytes }
        [void]$items.Add((New-HostCleanSuggestion -Kind 'unknown-large' -Target $path `
                    -Title '未声明的占用大户' `
                    -Recommendation '人工复核后在机器声明中新增条目；建议箱不参与删除' `
                    -Occurrences $runs.Count -TotalBytes $total -LastSeen ([string]$runs[$runs.Count - 1].ts)))
    }

    $byTarget = Get-HostCleanTargetHistory -History $historyList
    foreach ($target in $byTarget.Keys) {
        $runs = @($byTarget[$target])
        if ($runs.Count -eq 0) { continue }
        $lastSeen = [string]$runs[$runs.Count - 1].ts

        $skipped = @($runs | Where-Object { $_.status -eq 'skipped' })
        if ($skipped.Count -ge 3) {
            [void]$items.Add((New-HostCleanSuggestion -Kind 'frequent-skip' -Target $target `
                        -Title '条目长期被跳过' `
                        -Recommendation '复核该条目是否仍适用（不存在 / 被门拦截），必要时修正或删除声明' `
                        -Occurrences $skipped.Count -TotalBytes ([long]0) -LastSeen $lastSeen))
        }

        $deleted = @($runs | Where-Object { $_.status -eq 'deleted' })
        if ($deleted.Count -ge 3) {
            $reclaimed = [long]0
            foreach ($d in $deleted) { $reclaimed += [long]$d.reclaimed }
            if ($reclaimed -eq 0) {
                [void]$items.Add((New-HostCleanSuggestion -Kind 'zero-yield' -Target $target `
                            -Title '连续清理但零收益' `
                            -Recommendation '该条目可能已空或机制无效，复核后考虑移除声明' `
                            -Occurrences $deleted.Count -TotalBytes ([long]0) -LastSeen $lastSeen))
            }
        }

        $reclaimEvents = @($runs | Where-Object { $_.status -eq 'deleted' -or $_.status -eq 'migrated' })
        if ($reclaimEvents.Count -ge 1) {
            $growth = 0
            $growthBytes = [long]0
            for ($i = 1; $i -lt $runs.Count; $i++) {
                $prev = [long]$runs[$i - 1].bytes
                $curr = [long]$runs[$i].bytes
                if ($prev -gt 0 -and $curr -ge ($prev * 1.5)) {
                    $growth++
                    $growthBytes = $curr
                }
            }
            if ($growth -ge 1) {
                [void]$items.Add((New-HostCleanSuggestion -Kind 'regrowth' -Target $target `
                            -Title '清理 / 迁移后快速回涨' `
                            -Recommendation '回涨说明该路径被高频重建（迁移后原路径重新增长同样计入），复核是否应纳入清理、换机制或调整阈值' `
                            -Occurrences $growth -TotalBytes $growthBytes -LastSeen $lastSeen))
            }
        }

        $retainedActive = @($runs | Where-Object { $_.status -eq 'retained' -and $_.reason -match '活跃' })
        if ($retainedActive.Count -ge 3) {
            [void]$items.Add((New-HostCleanSuggestion -Kind 'threshold-drift' -Target $target `
                        -Title '长期因活跃被保留' `
                        -Recommendation '复核 age_days 是否过松；由人决定是否调整阈值' `
                        -Occurrences $retainedActive.Count -TotalBytes ([long]0) -LastSeen $lastSeen))
        }
    }

    # 第六类 orphan-app：账本历史 orphans 中 verdict=orphan 的目录按 path 聚合。
    # 只供人复核、[禁止] 参与执行；上限与 unknown-large 各自独立计数（见排序段）。
    # 旧账本行无 orphans 键（$null），与「八路全空未判 orphan」的行一样自然跳过。
    $orphanKey = @{}
    foreach ($record in $historyList) {
        $recordOrphans = $record.orphans
        if ($null -eq $recordOrphans) { continue }
        foreach ($o in @($recordOrphans)) {
            if ($null -eq $o) { continue }
            if ([string]$o.verdict -ne 'orphan') { continue }
            $p = [string]$o.path
            if ([string]::IsNullOrWhiteSpace($p)) { continue }
            if (-not $orphanKey.ContainsKey($p)) { $orphanKey[$p] = New-Object System.Collections.ArrayList }
            $bytes = [long]0
            if ($null -ne $o.bytes) { $bytes = [long]$o.bytes }
            [void]$orphanKey[$p].Add([pscustomobject]@{ ts = [string]$record.ts; bytes = $bytes })
        }
    }
    foreach ($path in $orphanKey.Keys) {
        $runs = @($orphanKey[$path])
        $total = [long]0
        foreach ($r in $runs) { $total += [long]$r.bytes }
        [void]$items.Add((New-HostCleanSuggestion -Kind 'orphan-app' -Target $path `
                    -Title '疑似孤儿分发器检测点' `
                    -Recommendation '八路无命中且命中分发器 marker；只供人工复核，不自动删除——先确认分发器确已卸载，再人工处理检测点目录' `
                    -Occurrences $runs.Count -TotalBytes $total -LastSeen ([string]$runs[$runs.Count - 1].ts)))
    }

    $sorted = @($items | Sort-Object -Property @{ Expression = { [long]$_.evidence.total_bytes }; Descending = $true })
    # orphan-app 与其余五类各自独立计数开放名额：孤儿建议不挤占 unknown-large
    # 的名额，反之亦然；超出的部分降级 observing。
    $openCount = 0
    $openOrphan = 0
    $final = New-Object System.Collections.ArrayList
    foreach ($item in $sorted) {
        if ($item.status -eq 'open') {
            if ([string]$item.kind -eq 'orphan-app') {
                if ($openOrphan -ge $MaxSuggestions) {
                    $item.status = 'observing'
                } else {
                    $openOrphan++
                }
            } else {
                if ($openCount -ge $MaxSuggestions) {
                    $item.status = 'observing'
                } else {
                    $openCount++
                }
            }
        }
        # 人工裁决在该条仍成立时优先于自动状态（含 observing 降级）。
        if ($null -ne $Decisions) {
            $key = [string]$item.kind + '|' + [string]$item.target
            if ($Decisions.ContainsKey($key)) {
                $decision = $Decisions[$key]
                $item.status = [string]$decision.status
                if (-not [string]::IsNullOrWhiteSpace([string]$decision.pointer)) {
                    $item | Add-Member -NotePropertyName pointer -NotePropertyValue ([string]$decision.pointer) -Force
                }
                if (-not [string]::IsNullOrWhiteSpace([string]$decision.reason)) {
                    $item | Add-Member -NotePropertyName reason -NotePropertyValue ([string]$decision.reason) -Force
                }
                if (-not [string]::IsNullOrWhiteSpace([string]$decision.review_after)) {
                    $item | Add-Member -NotePropertyName review_after -NotePropertyValue ([string]$decision.review_after) -Force
                }
            }
        }
        [void]$final.Add($item)
    }
    # 用一元逗号返回数组本体：直接 return 空数组会被 PowerShell 展开成无输出，
    # 调用方拿到 $null 后 @($null) 会变成「含一个 null 的数组」。
    return ,$final.ToArray()
}

function New-HostCleanMarkdown {
    param($Result, $Suggestions)

    $action = [string]$Result.action
    if ([string]::IsNullOrWhiteSpace($action)) { $action = 'clean' }
    $section = Get-HostGovernResultSection -Result $Result
    $actionLabel = '清理'
    if ($action -eq 'migrate') { $actionLabel = '迁移' }

    $sb = New-Object System.Text.StringBuilder

    [void]$sb.AppendLine('# 主机' + $actionLabel + '报告（' + [string]$Result.host + '）')
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine('- 生成时间：' + [string]$Result.generated_at)
    [void]$sb.AppendLine('- 动作：' + $action)
    [void]$sb.AppendLine('- 档位：' + [string]$Result.profile)
    [void]$sb.AppendLine('- 平台：' + [string]$Result.platform + '（支持：' + [string]$Result.supported + '）')
    [void]$sb.AppendLine('- 提权：' + [string]$Result.elevated)
    [void]$sb.AppendLine('- 年龄门：' + [string]$Result.age_days + ' 天')
    [void]$sb.AppendLine('- catalog：' + [string]$Result.catalog.path + '（条目 ' + [string]$Result.catalog.total + '，拒收 ' + @($Result.catalog.rejected).Count + '）')
    [void]$sb.AppendLine('')

    $totals = $section.totals
    [void]$sb.AppendLine('## 概要')
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine('| 项 | 数值 |')
    [void]$sb.AppendLine('|----|------|')
    [void]$sb.AppendLine('| 画像条目 | ' + @($Result.scan.inventory).Count + ' |')
    [void]$sb.AppendLine('| 候选 | ' + @($Result.scan.candidates).Count + ' |')
    [void]$sb.AppendLine('| 扫描期跳过 | ' + @($Result.scan.skipped).Count + ' |')
    if ($action -eq 'migrate') {
        [void]$sb.AppendLine('| 已迁移 | ' + [string]$totals.migrated + ' |')
        [void]$sb.AppendLine('| 保留 | ' + [string]$totals.retained + ' |')
        [void]$sb.AppendLine('| 跳过 | ' + [string]$totals.skipped + ' |')
        [void]$sb.AppendLine('| 已回滚 | ' + [string]$totals.rolled_back + ' |')
        [void]$sb.AppendLine('| 失败 | ' + [string]$totals.failed + ' |')
    } else {
        [void]$sb.AppendLine('| 删除 | ' + [string]$totals.deleted + ' |')
        [void]$sb.AppendLine('| 部分删除 | ' + [string]$totals.partial + ' |')
        [void]$sb.AppendLine('| 保留 | ' + [string]$totals.retained + ' |')
        [void]$sb.AppendLine('| 跳过 | ' + [string]$totals.skipped + ' |')
        [void]$sb.AppendLine('| 失败 | ' + [string]$totals.failed + ' |')
        [void]$sb.AppendLine('| 回收字节 | ' + [string]$totals.reclaimed_bytes + ' |')
        [void]$sb.AppendLine('| 文件删除 / 保留 / 失败 | ' + [string]$totals.files_deleted + ' / ' + [string]$totals.files_retained + ' / ' + [string]$totals.files_failed + ' |')
    }
    [void]$sb.AppendLine('')

    $actions = @($section.actions)
    if ($action -eq 'migrate') {
        [void]$sb.AppendLine('## 预检')
        [void]$sb.AppendLine('')
        $precheckRows = @($actions | Where-Object { $null -ne $_.precheck })
        if ($precheckRows.Count -eq 0) {
            [void]$sb.AppendLine('无')
        } else {
            [void]$sb.AppendLine('| 源 | 目标 | 可用空间（字节） | 需求空间（字节） | 空间 | 目标盘 | 源空闲 | 源子树 |')
            [void]$sb.AppendLine('|----|------|------------------|------------------|------|--------|--------|--------|')
            foreach ($a in $precheckRows) {
                $pc = $a.precheck
                [void]$sb.AppendLine('| ' + [string]$a.source + ' | ' + [string]$a.destination + ' | ' + [string]$pc.space_available_bytes + ' | ' + [string]$pc.space_required_bytes + ' | ' + [string]$pc.space_ok + ' | ' + [string]$pc.destination_ok + ' | ' + [string]$pc.source_idle + ' | ' + [string]$pc.nested_ok + ' |')
            }
        }
        [void]$sb.AppendLine('')
    }
    $sections = Get-HostGovernActionSections -Action $action
    foreach ($item in $sections) {
        [void]$sb.AppendLine('## ' + $item.title)
        [void]$sb.AppendLine('')
        $subset = @($actions | Where-Object { [string]$_.status -eq $item.status })
        if ($subset.Count -eq 0) {
            [void]$sb.AppendLine('无')
        } else {
            [void]$sb.AppendLine('| 目标 | 机制 | 文件删 / 留 / 失败 | 原因 | 回收字节 |')
            [void]$sb.AppendLine('|------|------|------------------|------|----------|')
            foreach ($a in $subset) {
                $label = [string]$a.target
                if ($label -eq '-' -and -not [string]::IsNullOrWhiteSpace([string]$a.param)) {
                    $label = '（' + [string]$a.param + '）'
                }
                $fileCounts = [string]$a.files_deleted + ' / ' + [string]$a.files_retained + ' / ' + [string]$a.files_failed
                $reasonText = [string]$a.reason
                $excluded = @()
                if ($null -ne $a.PSObject.Properties['excluded_paths']) { $excluded = @($a.excluded_paths) }
                if ($excluded.Count -gt 0) {
                    $reasonText = ($reasonText + '；已排除子条目：' + ($excluded -join '、')).TrimStart('；')
                }
                [void]$sb.AppendLine('| ' + $label + ' | ' + [string]$a.mechanism + ' | ' + $fileCounts + ' | ' + $reasonText + ' | ' + [string]$a.reclaimed_bytes + ' |')
            }
        }
        [void]$sb.AppendLine('')
    }

    # app-reclaim 的证据面：候选集与证据只在这里展开，路径机制行不进入本节。
    $appActions = @($actions | Where-Object { $null -ne $_ -and [string]$_.mechanism -eq 'app-reclaim' })
    if ($appActions.Count -gt 0) {
        [void]$sb.AppendLine('## 应用回收（app-reclaim）')
        [void]$sb.AppendLine('')
        foreach ($a in $appActions) {
            $accessor = ''
            $evidence = $null
            $items = @()
            if ($null -ne $a.app) {
                $accessor = [string]$a.app.accessor
                $evidence = $a.app.evidence
                $items = @($a.app.items)
            }
            [void]$sb.AppendLine('### ' + [string]$a.target + ' / ' + [string]$a.param)
            [void]$sb.AppendLine('')
            [void]$sb.AppendLine('- 状态：' + [string]$a.status)
            [void]$sb.AppendLine('- 候选 / 跳过 / 失败：' + [string]$a.candidates + ' / ' + [string]$a.skipped + ' / ' + [string]$a.failed)
            [void]$sb.AppendLine('- sqlite 访问器：' + $accessor)
            if (-not [string]::IsNullOrWhiteSpace([string]$a.rollback_path)) {
                [void]$sb.AppendLine('- 回滚脚本：' + [string]$a.rollback_path)
            } else {
                [void]$sb.AppendLine('- 回滚脚本：无（只读档 / 无变更 / 不可逆动作）')
            }
            if ($null -ne $evidence) {
                foreach ($key in @($evidence.Keys)) {
                    [void]$sb.AppendLine('- 证据 ' + [string]$key + '：' + [string]$evidence[$key])
                }
            }
            [void]$sb.AppendLine('')
            if ($items.Count -eq 0) {
                [void]$sb.AppendLine('无候选')
            } else {
                [void]$sb.AppendLine('| 候选 | 摘要 |')
                [void]$sb.AppendLine('|------|------|')
                foreach ($item in $items) {
                    $id = ''
                    $summary = ''
                    if ($null -ne $item) {
                        if ($null -ne $item.PSObject.Properties['id']) { $id = [string]$item.id }
                        if ($null -ne $item.PSObject.Properties['summary']) { $summary = [string]$item.summary }
                    }
                    [void]$sb.AppendLine('| ' + $id + ' | ' + $summary + ' |')
                }
            }
            [void]$sb.AppendLine('')
        }
    }

    [void]$sb.AppendLine('## 未进入候选（扫描期跳过）')
    [void]$sb.AppendLine('')
    $scanSkipped = @($Result.scan.skipped)
    if ($scanSkipped.Count -eq 0) {
        [void]$sb.AppendLine('无')
    } else {
        [void]$sb.AppendLine('| 目标 | 域 | 原因 |')
        [void]$sb.AppendLine('|------|----|------|')
        foreach ($s in $scanSkipped) {
            [void]$sb.AppendLine('| ' + [string]$s.target + ' | ' + [string]$s.domain + ' | ' + [string]$s.reason + ' |')
        }
    }
    [void]$sb.AppendLine('')

    [void]$sb.AppendLine('## 未知发现（只建议，不删除）')
    [void]$sb.AppendLine('')
    $unknown = @($Result.scan.unknown)
    if ($unknown.Count -eq 0) {
        [void]$sb.AppendLine('无')
    } else {
        [void]$sb.AppendLine('| 路径 | 字节 | 条目 | 深度 |')
        [void]$sb.AppendLine('|------|------|------|------|')
        foreach ($u in $unknown) {
            [void]$sb.AppendLine('| ' + [string]$u.path + ' | ' + [string]$u.bytes + ' | ' + [string]$u.entries + ' | ' + [string]$u.depth + ' |')
        }
    }
    [void]$sb.AppendLine('')

    # 孤儿候选（存活探针观测面）：只呈现观测结论，[禁止] 渲染成清理动作。
    # 全量三态进矩阵；只有带 marker 的条目才给「检测点」告警与副作用文案。
    [void]$sb.AppendLine('## 孤儿候选（只观测，不删除）')
    [void]$sb.AppendLine('')
    $orphans = @($Result.scan.orphans | Where-Object { $null -ne $_ })
    $probe = $Result.scan.probe
    if ($null -ne $probe) {
        $probeFailed = @($probe.failed_routes | Where-Object { $null -ne $_ })
        $failedText = '无'
        if ($probeFailed.Count -gt 0) { $failedText = ($probeFailed -join '、') }
        [void]$sb.AppendLine('- 采集：' + [string]$probe.routes_ok + ' / ' + [string]$probe.routes_total + ' 路成功（失败路由：' + $failedText + '）；扫描根 ' + @($probe.roots).Count + ' 个，深度 ' + [string]$probe.depth + '，预算 ' + [string]$probe.budget_seconds + ' 秒，耗时 ' + [string]$probe.elapsed_ms + ' ms')
        if ([bool]$probe.budget_exhausted) {
            [void]$sb.AppendLine('- 预算耗尽：部分孤儿体积未在预算内结算')
        }
    }
    [void]$sb.AppendLine('- 三态说明：活跃 = 任一路命中；孤儿 = 八路无命中且命中分发器 marker；未判定 = 证据不足（探针失败或无 marker）')
    [void]$sb.AppendLine('')
    if ($orphans.Count -eq 0) {
        [void]$sb.AppendLine('无')
        [void]$sb.AppendLine('')
    } else {
        $routeNames = Get-HostCleanProbeRouteNames
        [void]$sb.AppendLine('| 路径 | 三态 | ' + (($routeNames | ForEach-Object { [string]$_ }) -join ' | ') + ' |')
        [void]$sb.AppendLine(('|------|------| ' + ('-----| ' * $routeNames.Count)).TrimEnd())
        foreach ($o in $orphans) {
            $oHits = @($o.hit_routes | Where-Object { $null -ne $_ })
            $oFails = @($o.failed_routes | Where-Object { $null -ne $_ })
            $cells = @()
            foreach ($routeName in $routeNames) {
                $cell = '—'
                if ($oFails -contains [string]$routeName) { $cell = '失败' }
                elseif ($oHits -contains [string]$routeName) { $cell = '命中' }
                $cells += $cell
            }
            $verdictLabel = '未判定'
            if ([string]$o.verdict -eq 'alive') { $verdictLabel = '活跃' }
            elseif ([string]$o.verdict -eq 'orphan') { $verdictLabel = '孤儿' }
            [void]$sb.AppendLine('| ' + [string]$o.path + ' | ' + $verdictLabel + ' | ' + ($cells -join ' | ') + ' |')
        }
        [void]$sb.AppendLine('')

        foreach ($o in $orphans) {
            $oMarkers = @($o.markers | Where-Object { $null -ne $_ })
            [void]$sb.AppendLine('### ' + [string]$o.path)
            [void]$sb.AppendLine('')
            $markerText = '无'
            if ($oMarkers.Count -gt 0) { $markerText = ($oMarkers -join '；') }
            [void]$sb.AppendLine('- marker 出处：' + $markerText)
            $bytesText = '未结算'
            if (-not [string]::IsNullOrWhiteSpace([string]$o.bytes_reason)) { $bytesText = '未结算（' + [string]$o.bytes_reason + '）' }
            if ([bool]$o.bytes_settled) { $bytesText = [string]$o.bytes + ' 字节' }
            [void]$sb.AppendLine('- 体积：' + $bytesText)
            $declaredText = '边界外（不在 catalog 也不在机器声明内）'
            if ([bool]$o.declared) { $declaredText = '已声明（catalog / 机器声明覆盖）' }
            [void]$sb.AppendLine('- 声明状态：' + $declaredText)
            [void]$sb.AppendLine('- 判定原因：' + [string]$o.reason)
            $dispatchers = @()
            foreach ($m in $oMarkers) {
                if ([string]$m -match ' \(([a-z0-9][a-z0-9-]*)\)$') { $dispatchers += $Matches[1] }
            }
            $dispatchers = @($dispatchers | Select-Object -Unique)
            if ($dispatchers.Count -gt 0) {
                [void]$sb.AppendLine('- ⚠ 该目录是 ' + $dispatchers.Count + ' 个分发器的检测点（' + ($dispatchers -join '、') + '）：删除它将同时移除这些分发器的托管内容与检测点记录，影响后续分发、升级与记账。')
            }
            [void]$sb.AppendLine('')
        }
    }

    [void]$sb.AppendLine('## 建议')
    [void]$sb.AppendLine('')
    $items = @($Suggestions | Where-Object { $null -ne $_ })
    if ($items.Count -eq 0) {
        [void]$sb.AppendLine('无')
    } else {
        [void]$sb.AppendLine('| 类型 | 目标 | 状态 | 出现次数 | 累计字节 | 最后出现 | 建议 |')
        [void]$sb.AppendLine('|------|------|------|----------|----------|----------|------|')
        foreach ($s in $items) {
            $detail = [string]$s.recommendation
            if ($null -ne $s.PSObject.Properties['pointer'] -and -not [string]::IsNullOrWhiteSpace([string]$s.pointer)) {
                $detail = $detail + '（已转声明：' + [string]$s.pointer + '）'
            }
            if ($null -ne $s.PSObject.Properties['reason'] -and -not [string]::IsNullOrWhiteSpace([string]$s.reason)) {
                $detail = $detail + '（人工驳回：' + [string]$s.reason
                if ($null -ne $s.PSObject.Properties['review_after'] -and -not [string]::IsNullOrWhiteSpace([string]$s.review_after)) {
                    $detail = $detail + '；复核日期 ' + [string]$s.review_after
                }
                $detail = $detail + '）'
            }
            [void]$sb.AppendLine('| ' + [string]$s.kind + ' | ' + [string]$s.target + ' | ' + [string]$s.status + ' | ' + [string]$s.evidence.occurrences + ' | ' + [string]$s.evidence.total_bytes + ' | ' + [string]$s.evidence.last_seen + ' | ' + $detail + ' |')
        }
    }

    return $sb.ToString()
}

function Write-HostCleanArtifacts {
    param(
        [string]$DataDir,
        $Result,
        [hashtable]$Config = @{},
        [datetime]$Now = (Get-Date)
    )

    if (-not (Test-Path -LiteralPath $DataDir)) {
        [void](New-Item -ItemType Directory -Path $DataDir -Force)
    }

    $resultPath = Join-Path $DataDir 'result.json'
    [IO.File]::WriteAllText($resultPath, (ConvertTo-HostCleanJson -InputObject $Result), (New-Object System.Text.UTF8Encoding($false)))

    $ledgerPath = Join-Path $DataDir 'ledger.jsonl'
    $suggestionsPath = Join-Path $DataDir 'suggestions.json'

    $inventoryBytes = @{}
    foreach ($inv in @($Result.scan.inventory)) {
        if ($null -eq $inv) { continue }
        $inventoryBytes[[string]$inv.target] = [long]$inv.bytes
    }

    $action = [string]$Result.action
    if ([string]::IsNullOrWhiteSpace($action)) { $action = 'clean' }
    $section = Get-HostGovernResultSection -Result $Result

    $ledgerActions = New-Object System.Collections.ArrayList
    foreach ($a in @($section.actions)) {
        if ($null -eq $a) { continue }
        $target = [string]$a.target
        $bytes = [long]0
        if ($inventoryBytes.ContainsKey($target)) { $bytes = [long]$inventoryBytes[$target] }
        $row = [ordered]@{
            target          = $target
            status          = [string]$a.status
            reason          = [string]$a.reason
            reclaimed_bytes = [long]$a.reclaimed_bytes
            bytes           = $bytes
            files_deleted   = [int]$a.files_deleted
            files_retained  = [int]$a.files_retained
            files_failed    = [int]$a.files_failed
        }
        # app 动作行额外带候选计数与回滚指针（只做加法，路径行不受影响）。
        if ([string]$a.mechanism -eq 'app-reclaim') {
            $row['mechanism'] = [string]$a.mechanism
            $row['param'] = [string]$a.param
            $row['candidates'] = [int]$a.candidates
            $row['skipped'] = [int]$a.skipped
            $row['failed'] = [int]$a.failed
            $row['rollback_path'] = [string]$a.rollback_path
        }
        [void]$ledgerActions.Add($row)
    }

    $ledgerUnknown = New-Object System.Collections.ArrayList
    foreach ($u in @($Result.scan.unknown)) {
        if ($null -eq $u) { continue }
        [void]$ledgerUnknown.Add([ordered]@{ path = [string]$u.path; bytes = [long]$u.bytes })
    }

    # 孤儿观测随账本留痕：只观测、不参与执行；既有行结构不变（actions /
    # unknown 各行原样），orphans 为可选键——无孤儿轮不落键，历史行可读。
    $ledgerOrphans = New-Object System.Collections.ArrayList
    foreach ($o in @($Result.scan.orphans)) {
        if ($null -eq $o) { continue }
        [void]$ledgerOrphans.Add([ordered]@{
                path          = [string]$o.path
                verdict       = [string]$o.verdict
                markers       = @($o.markers)
                bytes         = $o.bytes
                bytes_settled = [bool]$o.bytes_settled
            })
    }

    $record = [ordered]@{
        schema   = $script:HostCleanLedgerSchema
        ts       = [string]$Result.generated_at
        host     = [string]$Result.host
        platform = [string]$Result.platform
        action   = $action
        profile  = [string]$Result.profile
        age_days = [int]$Result.age_days
        totals   = $section.totals
        actions  = $ledgerActions.ToArray()
        unknown  = $ledgerUnknown.ToArray()
    }
    if ($ledgerOrphans.Count -gt 0) {
        $record['orphans'] = $ledgerOrphans.ToArray()
    }
    Add-HostCleanLedgerLine -Path $ledgerPath -Record $record

    $history = Read-HostCleanLedger -Path $ledgerPath
    $maxSuggestions = 5
    if ($null -ne $Config -and $Config.ContainsKey('MaxSuggestions')) {
        $maxSuggestions = [int]$Config['MaxSuggestions']
    }
    $decisions = Get-HostCleanSuggestionDecisions -Path $suggestionsPath
    $suggestions = Get-HostCleanSuggestions -History $history -Result $Result -MaxSuggestions $maxSuggestions -Decisions $decisions

    $suggestionDoc = [ordered]@{
        schema       = $script:HostCleanSuggestionSchema
        generated_at = $Now.ToString('o')
        host         = [string]$Result.host
        items        = @($suggestions)
    }
    [IO.File]::WriteAllText($suggestionsPath, (ConvertTo-HostCleanJson -InputObject $suggestionDoc), (New-Object System.Text.UTF8Encoding($false)))

    $markdown = New-HostCleanMarkdown -Result $Result -Suggestions $suggestions
    $markdownPath = Join-Path $DataDir ($Now.ToString('yyyyMMdd-HHmmss') + '.md')
    [IO.File]::WriteAllText($markdownPath, $markdown, (New-Object System.Text.UTF8Encoding($false)))

    return [pscustomobject]@{
        result_path      = $resultPath
        markdown_path    = $markdownPath
        ledger_path      = $ledgerPath
        suggestions_path = $suggestionsPath
        suggestions      = $suggestions
    }
}
