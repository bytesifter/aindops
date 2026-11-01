# ================================================================
# @component: and-host-govern/scripts/lib/report
# @desc:      证据产物——result.json + Markdown 报告、单行追加账本、
#              建议箱（五类信号 + 证据字段 + 上限 + 观察中降级）。
#              建议箱只写不回灌：清理判定不读建议。
# @type:      impl
# ================================================================

if (-not (Get-Command ConvertTo-HostCleanJson -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'json.ps1')
}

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
        try { [void]$records.Add(($line | ConvertFrom-Json)) } catch { }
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

function Get-HostCleanSuggestions {
    param($History, $Result, [int]$MaxSuggestions = 5)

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

    $sorted = @($items | Sort-Object -Property @{ Expression = { [long]$_.evidence.total_bytes }; Descending = $true })
    $openCount = 0
    $final = New-Object System.Collections.ArrayList
    foreach ($item in $sorted) {
        if ($item.status -eq 'open') {
            if ($openCount -ge $MaxSuggestions) {
                $item.status = 'observing'
            } else {
                $openCount++
            }
        }
        [void]$final.Add($item)
    }
    return $final.ToArray()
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

    [void]$sb.AppendLine('## 建议')
    [void]$sb.AppendLine('')
    $items = @($Suggestions)
    if ($items.Count -eq 0) {
        [void]$sb.AppendLine('无')
    } else {
        [void]$sb.AppendLine('| 类型 | 目标 | 状态 | 出现次数 | 累计字节 | 最后出现 | 建议 |')
        [void]$sb.AppendLine('|------|------|------|----------|----------|----------|------|')
        foreach ($s in $items) {
            [void]$sb.AppendLine('| ' + [string]$s.kind + ' | ' + [string]$s.target + ' | ' + [string]$s.status + ' | ' + [string]$s.evidence.occurrences + ' | ' + [string]$s.evidence.total_bytes + ' | ' + [string]$s.evidence.last_seen + ' | ' + [string]$s.recommendation + ' |')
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
        [void]$ledgerActions.Add([ordered]@{
                target          = $target
                status          = [string]$a.status
                reason          = [string]$a.reason
                reclaimed_bytes = [long]$a.reclaimed_bytes
                bytes           = $bytes
                files_deleted   = [int]$a.files_deleted
                files_retained  = [int]$a.files_retained
                files_failed    = [int]$a.files_failed
            })
    }

    $ledgerUnknown = New-Object System.Collections.ArrayList
    foreach ($u in @($Result.scan.unknown)) {
        if ($null -eq $u) { continue }
        [void]$ledgerUnknown.Add([ordered]@{ path = [string]$u.path; bytes = [long]$u.bytes })
    }

    $record = [ordered]@{
        schema   = 'and-host-govern/ledger/1'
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
    Add-HostCleanLedgerLine -Path $ledgerPath -Record $record

    $history = Read-HostCleanLedger -Path $ledgerPath
    $maxSuggestions = 5
    if ($null -ne $Config -and $Config.ContainsKey('MaxSuggestions')) {
        $maxSuggestions = [int]$Config['MaxSuggestions']
    }
    $suggestions = Get-HostCleanSuggestions -History $history -Result $Result -MaxSuggestions $maxSuggestions

    $suggestionDoc = [ordered]@{
        schema       = 'and-host-govern/suggestions/1'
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
