# ================================================================
# @component: and-localenv-govern/scripts/app/opencode
# @desc:      opencode 应用状态回收适配器——五个动作：worktree 注册表去重、
#              空壳 worktree 清理、项目归档、孤儿会话归档、数据库备份裁剪。
#              三段式契约：Get-AppActions（声明）/ Get-AppCandidates（只读勘探）
#              / Invoke-AppAction（执行 + 回滚脚本）。
#              本文件由 scripts/lib/app.ps1 在函数作用域内 dot-source，不独立运行。
# @type:      impl
# ================================================================

function ConvertTo-OpenCodeEpochMs {
    param($Time)

    if ($null -eq $Time) { $Time = Get-Date }
    return [long]([DateTimeOffset]$Time).ToUnixTimeMilliseconds()
}

function Get-OpenCodeDatabase {
    param([hashtable]$Context = @{})

    $db = ''
    if ($Context.ContainsKey('database')) { $db = [string]$Context['database'] }
    if ([string]::IsNullOrWhiteSpace($db)) { throw '未声明 opencode 数据库路径' }
    if (-not (Test-Path -LiteralPath $db)) { throw ('数据库不存在：' + $db) }
    return [IO.Path]::GetFullPath($db)
}

function Get-OpenCodeContextNumber {
    param([hashtable]$Context, [string]$Key, [double]$Fallback)

    if ($Context.ContainsKey($Key)) {
        $raw = $Context[$Key]
        if ($null -ne $raw -and [string]$raw -ne '') { return [double]$raw }
    }
    return $Fallback
}

function Get-OpenCodeNormalizedDirectory {
    param([string]$Directory)

    # Windows 上 D:/x 与 D:\x 必然同路径：只在同一 project_id 内归一化去重。
    return $Directory.Replace('/', '\').TrimEnd('\').ToLowerInvariant()
}

function Test-OpenCodeLiveWorktreeDirectory {
    param([string]$Directory)

    if ([string]::IsNullOrWhiteSpace($Directory)) { return $false }
    if (-not (Test-Path -LiteralPath $Directory)) { return $false }
    return (Test-Path -LiteralPath (Join-Path $Directory '.git'))
}

function Get-OpenCodeEntryCount {
    param([string]$Directory)

    try {
        $items = @([IO.Directory]::EnumerateFileSystemEntries($Directory))
        return $items.Count
    } catch {
        return -1
    }
}

function Test-OpenCodeSafeDirectory {
    param([string]$Directory, [string]$CurrentLocation)

    # 空壳目录清理的硬地板：绝对路径、层级足够深、不是当前工作目录的祖先/自身、
    # 不是重解析点。任一条不满足就拒绝入选。
    if ([string]::IsNullOrWhiteSpace($Directory)) { return $false }
    if (-not [IO.Path]::IsPathRooted($Directory)) { return $false }
    $full = [IO.Path]::GetFullPath($Directory)
    if ($full.TrimEnd('\').Length -lt 6) { return $false }
    if ($full -eq [IO.Path]::GetPathRoot($full)) { return $false }

    $here = $CurrentLocation
    if (-not [string]::IsNullOrWhiteSpace($here)) {
        $hereFull = [IO.Path]::GetFullPath($here).TrimEnd('\')
        $target = $full.TrimEnd('\')
        if ($hereFull -eq $target) { return $false }
        if ($hereFull.StartsWith($target + '\', [StringComparison]::OrdinalIgnoreCase)) { return $false }
    }

    try {
        $item = Get-Item -LiteralPath $full -Force -ErrorAction Stop
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { return $false }
    } catch {
        return $false
    }
    return $true
}

function Get-OpenCodeDedupeCandidates {
    param([hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $rows = @(Invoke-HostCleanSqliteQuery -Database $db `
            -Sql 'SELECT rowid AS row_id, project_id, directory, strategy, time_created FROM worktree ORDER BY project_id, directory')

    $groups = @{}
    foreach ($row in $rows) {
        $key = [string]$row.project_id + '|' + (Get-OpenCodeNormalizedDirectory -Directory ([string]$row.directory))
        if (-not $groups.ContainsKey($key)) { $groups[$key] = New-Object System.Collections.ArrayList }
        [void]$groups[$key].Add($row)
    }

    $candidates = New-Object System.Collections.ArrayList
    $groupCount = 0
    foreach ($key in @($groups.Keys | Sort-Object)) {
        $list = @($groups[$key])
        if ($list.Count -lt 2) { continue }
        $groupCount++
        $ordered = @($list | Sort-Object -Property @{ Expression = { [long]$_.time_created } }, @{ Expression = { [long]$_.row_id } })
        $keep = $ordered[0]
        for ($i = 1; $i -lt $ordered.Count; $i++) {
            $dup = $ordered[$i]
            [void]$candidates.Add([pscustomobject]@{
                    id            = 'worktree:' + [string]$dup.project_id + ':' + [string]$dup.directory
                    summary       = '重复注册行：保留 ' + [string]$keep.directory + '（time_created=' + [string]$keep.time_created + '），删除本行（time_created=' + [string]$dup.time_created + '）'
                    project_id    = [string]$dup.project_id
                    directory     = [string]$dup.directory
                    strategy      = $(if ($null -ne $dup.strategy) { [string]$dup.strategy } else { $null })
                    time_created  = [long]$dup.time_created
                    kept_directory = [string]$keep.directory
                })
        }
    }

    return @{
        candidates = @($candidates)
        evidence   = [ordered]@{
            rows_total      = $rows.Count
            duplicate_groups = $groupCount
            removable_rows  = $candidates.Count
        }
    }
}

function Get-OpenCodeEmptyWorktreeCandidates {
    param([hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $rows = @(Invoke-HostCleanSqliteQuery -Database $db `
            -Sql 'SELECT project_id, directory, strategy, time_created FROM worktree ORDER BY project_id, directory')
    $sessionDirs = @{}
    foreach ($s in @(Invoke-HostCleanSqliteQuery -Database $db -Sql 'SELECT DISTINCT directory FROM session_v2')) {
        $norm = Get-OpenCodeNormalizedDirectory -Directory ([string]$s.directory)
        if (-not $sessionDirs.ContainsKey($norm)) { $sessionDirs[$norm] = $true }
    }

    $here = (Get-Location).Path
    $candidates = New-Object System.Collections.ArrayList
    $retained = [ordered]@{ missing = 0; has_git = 0; referenced = 0; not_empty = 0; unsafe = 0 }
    foreach ($row in $rows) {
        $dir = [Environment]::ExpandEnvironmentVariables([string]$row.directory)
        $norm = Get-OpenCodeNormalizedDirectory -Directory $dir
        if (-not (Test-Path -LiteralPath $dir)) { $retained.missing++; continue }
        if (-not (Test-OpenCodeSafeDirectory -Directory $dir -CurrentLocation $here)) { $retained.unsafe++; continue }
        if (Test-Path -LiteralPath (Join-Path $dir '.git')) { $retained.has_git++; continue }
        if ($sessionDirs.ContainsKey($norm)) { $retained.referenced++; continue }
        $count = Get-OpenCodeEntryCount -Directory $dir
        if ($count -ne 0) { $retained.not_empty++; continue }
        [void]$candidates.Add([pscustomobject]@{
                id           = 'worktree:' + [string]$row.project_id + ':' + [string]$row.directory
                summary      = '空壳目录（0 条目、无 .git、无会话引用）：' + [string]$row.directory
                project_id   = [string]$row.project_id
                directory    = $dir
                strategy     = $(if ($null -ne $row.strategy) { [string]$row.strategy } else { $null })
                time_created = [long]$row.time_created
            })
    }

    return @{
        candidates = @($candidates)
        evidence   = [ordered]@{
            rows_total      = $rows.Count
            empty_worktrees = $candidates.Count
            retained        = $retained
        }
    }
}

function Get-OpenCodeArchiveProjectCandidates {
    param([hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $nowMs = ConvertTo-OpenCodeEpochMs -Time $Context['now']
    $activeDays = Get-OpenCodeContextNumber -Context $Context -Key 'active_window_days' -Fallback 7
    $threshold = $nowMs - [long]($activeDays * 86400000)

    $rows = @(Invoke-HostCleanSqliteQuery -Database $db -Sql @'
SELECT p.id AS id, p.name AS name, p.worktree AS worktree, p.time_archived AS time_archived,
       (SELECT count(*) FROM session_v2 s
         WHERE s.project_id = p.id AND s.time_archived IS NULL
           AND (s.time_busy IS NOT NULL OR s.time_updated >= ?)) AS active_sessions,
       (SELECT count(*) FROM session_v2 s
         WHERE s.project_id = p.id AND s.time_archived IS NULL) AS open_sessions
FROM project p
WHERE p.time_archived IS NULL
ORDER BY p.id
'@ -Parameters @([long]$threshold))

    $worktreeRows = @(Invoke-HostCleanSqliteQuery -Database $db -Sql 'SELECT project_id, directory FROM worktree')
    $liveByProject = @{}
    foreach ($w in $worktreeRows) {
        $pid_ = [string]$w.project_id
        if (-not $liveByProject.ContainsKey($pid_)) { $liveByProject[$pid_] = $false }
        if (Test-OpenCodeLiveWorktreeDirectory -Directory ([Environment]::ExpandEnvironmentVariables([string]$w.directory))) {
            $liveByProject[$pid_] = $true
        }
    }

    $candidates = New-Object System.Collections.ArrayList
    $retained = [ordered]@{ active_sessions = 0; live_worktree = 0 }
    foreach ($row in $rows) {
        $pid_ = [string]$row.id
        if ([int]$row.active_sessions -gt 0) { $retained.active_sessions++; continue }
        if ($liveByProject.ContainsKey($pid_) -and $liveByProject[$pid_]) { $retained.live_worktree++; continue }
        [void]$candidates.Add([pscustomobject]@{
                id             = 'project:' + $pid_
                summary        = '可归档项目：' + $(if ([string]::IsNullOrWhiteSpace([string]$row.name)) { [string]$row.worktree } else { [string]$row.name }) + '（未归档会话 ' + [string]$row.open_sessions + ' 条且均不活跃）'
                project_id     = $pid_
                name           = [string]$row.name
                worktree       = [string]$row.worktree
                open_sessions  = [int]$row.open_sessions
            })
    }

    return @{
        candidates = @($candidates)
        evidence   = [ordered]@{
            unarchived_projects = $rows.Count
            archivable          = $candidates.Count
            active_window_days  = $activeDays
            retained            = $retained
        }
    }
}

function Get-OpenCodeOrphanSessionCandidates {
    param([hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $rows = @(Invoke-HostCleanSqliteQuery -Database $db -Sql @'
SELECT s.id AS id, s.project_id AS project_id, s.slug AS slug, s.title AS title, s.time_updated AS time_updated
FROM session_v2 s
JOIN project p ON p.id = s.project_id
WHERE p.time_archived IS NOT NULL AND s.time_archived IS NULL
ORDER BY s.project_id, s.id
'@)

    $candidates = New-Object System.Collections.ArrayList
    foreach ($row in $rows) {
        $title = [string]$row.title
        if ([string]::IsNullOrWhiteSpace($title)) { $title = [string]$row.slug }
        [void]$candidates.Add([pscustomobject]@{
                id         = 'session:' + [string]$row.id
                summary    = '孤儿会话（所属项目已归档）：' + $title
                session_id = [string]$row.id
                project_id = [string]$row.project_id
            })
    }

    return @{
        candidates = @($candidates)
        evidence   = [ordered]@{
            orphan_sessions = $candidates.Count
        }
    }
}

function Get-OpenCodeBackupCandidates {
    param([hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $dir = Split-Path -Parent $db
    $base = Split-Path -Leaf $db
    $candidates = New-Object System.Collections.ArrayList
    $total = [long]0

    # 只认 <库名>.bak-* 与 <库名>-wal.bak-*；当前库、当前 WAL/SHM 永不入选。
    $files = @(Get-ChildItem -LiteralPath $dir -File -Force -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like ($base + '*.bak-*') })
    foreach ($file in $files) {
        if ($file.Name -eq $base) { continue }
        if ($file.Name -eq ($base + '-wal') -or $file.Name -eq ($base + '-shm')) { continue }
        $total += [long]$file.Length
        [void]$candidates.Add([pscustomobject]@{
                id           = 'file:' + $file.FullName
                summary      = '数据库备份文件：' + $file.Name + '（' + [string]$file.Length + ' 字节）'
                path         = $file.FullName
                bytes        = [long]$file.Length
                last_write   = $file.LastWriteTime.ToString('o')
            })
    }

    return @{
        candidates = @($candidates)
        evidence   = [ordered]@{
            database        = $db
            backup_files    = $candidates.Count
            backup_bytes    = $total
        }
    }
}

function Get-AppActions {
    return @(
        [pscustomobject]@{
            id                = 'dedupe-worktree-registry'
            description       = '删除 worktree 注册表中同一 (project_id, 归一化目录) 的重复行，保留 time_created 最早的一行'
        }
        [pscustomobject]@{
            id                = 'drop-empty-worktrees'
            description       = '删除空壳 worktree 目录（0 条目、无 .git、无会话引用）及其注册行；目录需人工重建'
        }
        [pscustomobject]@{
            id                = 'archive-projects'
            description       = '按 D5 三条判据归档无活跃引用且未归档的项目（只写 time_archived，绝不删除）'
        }
        [pscustomobject]@{
            id                = 'reclaim-orphan-sessions'
            description       = '归档所属项目已归档、自身仍未归档的孤儿会话（默认只建议）'
        }
        [pscustomobject]@{
            id                = 'prune-db-backups'
            description       = '删除 opencode.db*.bak-* 历史备份文件；不可恢复，永不触碰当前库与当前 WAL'
        }
    )
}

function Get-AppCandidates {
    param(
        [string]$Action,
        [hashtable]$Context = @{}
    )

    switch ($Action) {
        'dedupe-worktree-registry' { return Get-OpenCodeDedupeCandidates -Context $Context }
        'drop-empty-worktrees' { return Get-OpenCodeEmptyWorktreeCandidates -Context $Context }
        'archive-projects' { return Get-OpenCodeArchiveProjectCandidates -Context $Context }
        'reclaim-orphan-sessions' { return Get-OpenCodeOrphanSessionCandidates -Context $Context }
        'prune-db-backups' { return Get-OpenCodeBackupCandidates -Context $Context }
        default { throw ('未知动作：' + $Action) }
    }
}

function Format-OpenCodeSqlLiteral {
    param($Value)

    if ($null -eq $Value) { return 'NULL' }
    if ($Value -is [bool]) { if ($Value) { return '1' } else { return '0' } }
    if ($Value -is [int] -or $Value -is [long] -or $Value -is [double] -or $Value -is [decimal]) {
        return [string]$Value
    }
    return "'" + ([string]$Value).Replace("'", "''") + "'"
}

function Write-OpenCodeRollback {
    param([string]$Path, [string]$Header, [string[]]$Statements, [string[]]$Notes = @())

    if ([string]::IsNullOrWhiteSpace($Path)) { throw '回滚脚本路径为空' }
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.AppendLine('-- ' + $Header)
    [void]$sb.AppendLine('-- 生成时间：' + (Get-Date).ToString('o'))
    [void]$sb.AppendLine('-- 由 and-localenv-govern 生成；重放该脚本即可撤销本次动作。')
    foreach ($note in @($Notes)) {
        if (-not [string]::IsNullOrWhiteSpace($note)) { [void]$sb.AppendLine('-- ' + $note) }
    }
    [void]$sb.AppendLine('')
    foreach ($statement in @($Statements)) {
        if ([string]::IsNullOrWhiteSpace($statement)) { continue }
        [void]$sb.AppendLine($statement.TrimEnd())
    }
    [IO.File]::WriteAllText($Path, $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
}

function Complete-OpenCodeRun {
    param(
        [int]$Applied = 0,
        [int]$Skipped = 0,
        [int]$Failed = 0,
        [long]$ReclaimedBytes = 0,
        [string]$RollbackPath = '',
        [string]$Reason = ''
    )

    return [pscustomobject]@{
        applied         = $Applied
        skipped         = $Skipped
        failed          = $Failed
        reclaimed_bytes = [long]$ReclaimedBytes
        rollback_path   = $RollbackPath
        reason          = $Reason
    }
}

function Invoke-OpenCodeDedupeWorktrees {
    param($Candidates = @(), [hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $statements = New-Object System.Collections.ArrayList
    $applied = 0
    $skipped = 0
    $failed = 0
    $failures = New-Object System.Collections.ArrayList

    foreach ($item in @($Candidates)) {
        $run = Invoke-HostCleanSqliteExec -Database $db `
            -Sql 'DELETE FROM worktree WHERE project_id = ? AND directory = ?' `
            -Parameters @([string]$item.project_id, [string]$item.directory)
        if (-not $run.ok) { $failed++; [void]$failures.Add([string]$run.error); continue }
        if ([int]$run.changes -lt 1) { $skipped++; continue }
        $applied++
        [void]$statements.Add('INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES (' +
            (Format-OpenCodeSqlLiteral -Value ([string]$item.project_id)) + ', ' +
            (Format-OpenCodeSqlLiteral -Value ([string]$item.directory)) + ', ' +
            (Format-OpenCodeSqlLiteral -Value $item.strategy) + ', ' +
            (Format-OpenCodeSqlLiteral -Value ([long]$item.time_created)) + ');')
    }

    $rollbackPath = ''
    if ($statements.Count -gt 0) {
        $rollbackPath = [string]$Context['rollback_path']
        Write-OpenCodeRollback -Path $rollbackPath -Header 'opencode worktree 注册表去重回滚' -Statements $statements.ToArray()
    }
    $reason = '删除重复注册行 ' + $applied + ' 条'
    if ($failures.Count -gt 0) { $reason = $reason + '；失败原因：' + (($failures | Select-Object -First 3) -join ' | ') }
    return Complete-OpenCodeRun -Applied $applied -Skipped $skipped -Failed $failed -RollbackPath $rollbackPath -Reason $reason
}

function Invoke-OpenCodeDropEmptyWorktrees {
    param($Candidates = @(), [hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $statements = New-Object System.Collections.ArrayList
    $notes = New-Object System.Collections.ArrayList
    $applied = 0
    $skipped = 0
    $failed = 0
    $failures = New-Object System.Collections.ArrayList
    $here = (Get-Location).Path

    foreach ($item in @($Candidates)) {
        $dir = [string]$item.directory
        # 删前复验：目录仍在、安全、0 条目、无 .git。
        if (-not (Test-Path -LiteralPath $dir)) { $skipped++; continue }
        if (-not (Test-OpenCodeSafeDirectory -Directory $dir -CurrentLocation $here)) { $skipped++; continue }
        if (Test-Path -LiteralPath (Join-Path $dir '.git')) { $skipped++; continue }
        if ((Get-OpenCodeEntryCount -Directory $dir) -ne 0) { $skipped++; continue }

        $removed = $false
        try {
            [IO.Directory]::Delete([IO.Path]::GetFullPath($dir), $false)
            $removed = $true
        } catch {
            $failed++
            [void]$failures.Add($dir + '：' + $_.Exception.Message)
            continue
        }
        if (-not $removed) { $skipped++; continue }

        $run = Invoke-HostCleanSqliteExec -Database $db `
            -Sql 'DELETE FROM worktree WHERE project_id = ? AND directory = ?' `
            -Parameters @([string]$item.project_id, [string]$item.directory)
        if (-not $run.ok) {
            $failed++
            [void]$failures.Add($dir + '：注册行删除失败 ' + [string]$run.error)
            continue
        }
        $applied++
        [void]$statements.Add('INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES (' +
            (Format-OpenCodeSqlLiteral -Value ([string]$item.project_id)) + ', ' +
            (Format-OpenCodeSqlLiteral -Value ([string]$item.directory)) + ', ' +
            (Format-OpenCodeSqlLiteral -Value $item.strategy) + ', ' +
            (Format-OpenCodeSqlLiteral -Value ([long]$item.time_created)) + ');')
        [void]$notes.Add('目录需人工重建（原为空壳）：' + $dir)
    }

    $rollbackPath = ''
    if ($statements.Count -gt 0) {
        $rollbackPath = [string]$Context['rollback_path']
        Write-OpenCodeRollback -Path $rollbackPath -Header 'opencode 空壳 worktree 清理回滚' -Statements $statements.ToArray() -Notes $notes.ToArray()
    }
    $reason = '删除空壳 worktree 目录 ' + $applied + ' 个'
    if ($failures.Count -gt 0) { $reason = $reason + '；失败原因：' + (($failures | Select-Object -First 3) -join ' | ') }
    return Complete-OpenCodeRun -Applied $applied -Skipped $skipped -Failed $failed -RollbackPath $rollbackPath -Reason $reason
}

function Invoke-OpenCodeArchiveProjects {
    param($Candidates = @(), [hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $nowMs = ConvertTo-OpenCodeEpochMs -Time $Context['now']
    $ids = New-Object System.Collections.ArrayList
    $applied = 0
    $skipped = 0
    $failed = 0
    $failures = New-Object System.Collections.ArrayList

    foreach ($item in @($Candidates)) {
        # 只写 time_archived；[禁止] 任何 DELETE FROM project（外键级联会带走会话与注册表）。
        $run = Invoke-HostCleanSqliteExec -Database $db `
            -Sql 'UPDATE project SET time_archived = ? WHERE id = ? AND time_archived IS NULL' `
            -Parameters @([long]$nowMs, [string]$item.project_id)
        if (-not $run.ok) { $failed++; [void]$failures.Add([string]$run.error); continue }
        if ([int]$run.changes -lt 1) { $skipped++; continue }
        $applied++
        [void]$ids.Add([string]$item.project_id)
    }

    $rollbackPath = ''
    if ($ids.Count -gt 0) {
        $rollbackPath = [string]$Context['rollback_path']
        $quoted = @($ids | ForEach-Object { Format-OpenCodeSqlLiteral -Value $_ })
        Write-OpenCodeRollback -Path $rollbackPath -Header 'opencode 项目归档回滚' `
            -Statements @('UPDATE project SET time_archived = NULL WHERE id IN (' + ($quoted -join ', ') + ');')
    }
    $reason = '归档项目 ' + $applied + ' 个'
    if ($failures.Count -gt 0) { $reason = $reason + '；失败原因：' + (($failures | Select-Object -First 3) -join ' | ') }
    return Complete-OpenCodeRun -Applied $applied -Skipped $skipped -Failed $failed -RollbackPath $rollbackPath -Reason $reason
}

function Invoke-OpenCodeReclaimOrphanSessions {
    param($Candidates = @(), [hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $nowMs = ConvertTo-OpenCodeEpochMs -Time $Context['now']
    $ids = New-Object System.Collections.ArrayList
    $applied = 0
    $skipped = 0
    $failed = 0
    $failures = New-Object System.Collections.ArrayList

    foreach ($item in @($Candidates)) {
        $run = Invoke-HostCleanSqliteExec -Database $db `
            -Sql 'UPDATE session_v2 SET time_archived = ? WHERE id = ? AND time_archived IS NULL' `
            -Parameters @([long]$nowMs, [string]$item.session_id)
        if (-not $run.ok) { $failed++; [void]$failures.Add([string]$run.error); continue }
        if ([int]$run.changes -lt 1) { $skipped++; continue }
        $applied++
        [void]$ids.Add([string]$item.session_id)
    }

    $rollbackPath = ''
    if ($ids.Count -gt 0) {
        $rollbackPath = [string]$Context['rollback_path']
        $statements = New-Object System.Collections.ArrayList
        # 分批写，避免单条 SQL 过长（大批孤儿会话时仍可重放）。
        $chunk = 200
        for ($i = 0; $i -lt $ids.Count; $i += $chunk) {
            $slice = @($ids[$i..([Math]::Min($i + $chunk - 1, $ids.Count - 1))] | ForEach-Object { Format-OpenCodeSqlLiteral -Value $_ })
            [void]$statements.Add('UPDATE session_v2 SET time_archived = NULL WHERE id IN (' + ($slice -join ', ') + ');')
        }
        Write-OpenCodeRollback -Path $rollbackPath -Header 'opencode 孤儿会话归档回滚' -Statements $statements.ToArray()
    }
    $reason = '归档孤儿会话 ' + $applied + ' 条'
    if ($failures.Count -gt 0) { $reason = $reason + '；失败原因：' + (($failures | Select-Object -First 3) -join ' | ') }
    return Complete-OpenCodeRun -Applied $applied -Skipped $skipped -Failed $failed -RollbackPath $rollbackPath -Reason $reason
}

function Invoke-OpenCodePruneBackups {
    param($Candidates = @(), [hashtable]$Context = @{})

    $db = Get-OpenCodeDatabase -Context $Context
    $applied = 0
    $skipped = 0
    $failed = 0
    $bytes = [long]0
    $failures = New-Object System.Collections.ArrayList

    foreach ($item in @($Candidates)) {
        $path = [string]$item.path
        if (-not (Test-Path -LiteralPath $path)) { $skipped++; continue }
        if ([IO.Path]::GetFullPath($path) -eq $db) { $skipped++; continue }
        if ([IO.Path]::GetFileName($path) -like (Split-Path -Leaf $db)) { $skipped++; continue }
        try {
            $size = [long](Get-Item -LiteralPath $path -Force).Length
            Remove-Item -LiteralPath $path -Force -ErrorAction Stop
            $applied++
            $bytes += $size
        } catch {
            $failed++
            [void]$failures.Add($path + '：' + $_.Exception.Message)
        }
    }

    $reason = '删除数据库备份 ' + $applied + ' 个（不可逆，无回滚脚本）'
    if ($failures.Count -gt 0) { $reason = $reason + '；失败原因：' + (($failures | Select-Object -First 3) -join ' | ') }
    return Complete-OpenCodeRun -Applied $applied -Skipped $skipped -Failed $failed -ReclaimedBytes $bytes -Reason $reason
}

function Invoke-AppAction {
    param(
        [string]$Action,
        $Candidates = @(),
        [hashtable]$Context = @{}
    )

    switch ($Action) {
        'dedupe-worktree-registry' { return Invoke-OpenCodeDedupeWorktrees -Candidates $Candidates -Context $Context }
        'drop-empty-worktrees' { return Invoke-OpenCodeDropEmptyWorktrees -Candidates $Candidates -Context $Context }
        'archive-projects' { return Invoke-OpenCodeArchiveProjects -Candidates $Candidates -Context $Context }
        'reclaim-orphan-sessions' { return Invoke-OpenCodeReclaimOrphanSessions -Candidates $Candidates -Context $Context }
        'prune-db-backups' { return Invoke-OpenCodePruneBackups -Candidates $Candidates -Context $Context }
        default { throw ('未知动作：' + $Action) }
    }
}
