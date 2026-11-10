# ================================================================
# @component: and-localenv-govern/scripts/lib/app
# @desc:      应用状态回收（app-reclaim）——sqlite 访问器按序探测
#              （sqlite3 → node:sqlite → bun:sqlite）、只读查询 / 带
#              busy_timeout 的写入、适配器动态加载与三段式契约分派、
#              report-only 只出候选、失败不影响其余条目。
# @type:      impl
# ================================================================

$script:HostCleanAppAccessorProbed = $false
$script:HostCleanAppAccessor = $null
$script:HostCleanAppContractFunctions = @('Get-AppActions', 'Get-AppCandidates', 'Invoke-AppAction')

function Get-HostCleanAppHelperPath {
    return (Join-Path (Join-Path $PSScriptRoot 'sqlite') 'query.js')
}

function ConvertTo-HostCleanBase64 {
    param([string]$Text)
    return [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$Text))
}

function ConvertTo-HostCleanSqlLiteral {
    param($Value)

    # 仅 sqlite3 CLI 兜底路径使用：node / bun 路径走占位符绑定，不做字符串拼接。
    if ($null -eq $Value) { return 'NULL' }
    if ($Value -is [bool]) { if ($Value) { return '1' } else { return '0' } }
    if ($Value -is [int] -or $Value -is [long] -or $Value -is [double] -or $Value -is [decimal]) {
        return [string]$Value
    }
    return "'" + ([string]$Value).Replace("'", "''") + "'"
}

function Expand-HostCleanSqliteParameters {
    param([string]$Sql, [object[]]$Parameters = @())

    # sqlite3 CLI 没有稳定的参数绑定入口：按出现顺序内联并向单引号转义。
    # 适配器生成的 SQL 不把 `?` 用作字面量，故此处按顺序替换是安全的。
    $list = @($Parameters)
    if ($list.Count -eq 0) { return $Sql }
    $sb = New-Object System.Text.StringBuilder
    $index = 0
    foreach ($ch in $Sql.ToCharArray()) {
        if ($ch -eq '?' -and $index -lt $list.Count) {
            [void]$sb.Append((ConvertTo-HostCleanSqlLiteral -Value $list[$index]))
            $index++
        } else {
            [void]$sb.Append($ch)
        }
    }
    return $sb.ToString()
}

function Invoke-HostCleanSqliteHelperRun {
    param(
        [string]$Command,
        [string]$Helper,
        [string]$Mode,
        [string]$Database,
        [string]$Sql = '',
        [object[]]$Parameters = @(),
        [string]$ScriptPath = ''
    )

    $result = [pscustomobject]@{ ok = $false; rows = @(); changes = 0; error = ''; busy = $false }

    $sqlArg = $ScriptPath
    if ($Mode -ne 'script') { $sqlArg = ConvertTo-HostCleanBase64 -Text $Sql }

    $argv = @($Helper, $Mode, $Database, $sqlArg)
    if ($Mode -ne 'script' -and @($Parameters).Count -gt 0) {
        $json = ConvertTo-Json -InputObject ([object[]]@($Parameters)) -Compress -Depth 8
        $argv += (ConvertTo-HostCleanBase64 -Text $json)
    }

    # PS 5.1 在 ErrorActionPreference=Stop 下会把原生命令的 stderr 变成终止错误：
    # 调用点必须局部降级，才能拿到退出码与错误文本。
    $savedPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $out = & $Command @argv 2>&1
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $savedPreference
    }
    $text = (@($out) -join "`n").Trim()
    if ($text -eq '') {
        $result.error = '访问器无输出（退出码 ' + [string]$code + '）'
        return $result
    }

    try {
        $parsed = ConvertFrom-Json -InputObject $text
    } catch {
        $result.error = '访问器输出不可解析：' + $text
        return $result
    }

    if ($code -ne 0) {
        $payload = @($parsed)
        if ($payload.Count -gt 0 -and $null -ne $payload[0].PSObject.Properties['error']) {
            $result.error = [string]$payload[0].error
            $result.busy = [bool]$payload[0].busy
        } else {
            $result.error = $text
        }
        return $result
    }

    if ($Mode -eq 'query') {
        $result.rows = @($parsed)
    } else {
        $result.changes = 0
        $payload = @($parsed)
        if ($payload.Count -gt 0 -and $null -ne $payload[0].PSObject.Properties['changes']) {
            $result.changes = [int]$payload[0].changes
        }
    }
    $result.ok = $true
    return $result
}

function Invoke-HostCleanSqlite3Run {
    param(
        [string]$Command,
        [string]$Mode,
        [string]$Database,
        [string]$Sql = '',
        [object[]]$Parameters = @(),
        [string]$ScriptPath = ''
    )

    $result = [pscustomobject]@{ ok = $false; rows = @(); changes = 0; error = ''; busy = $false }
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('hostclean-sql-' + [guid]::NewGuid().ToString('N') + '.sql')

    try {
        $body = ''
        if ($Mode -eq 'script') {
            if (-not (Test-Path -LiteralPath $ScriptPath)) {
                $result.error = '回滚脚本不存在：' + $ScriptPath
                return $result
            }
            $body = Get-Content -LiteralPath $ScriptPath -Raw -Encoding UTF8
        } else {
            # SQL 走 UTF-8 临时文件 + `.read`：经命令行传参会被 Windows 的
            # ANSI 转换改写非 ASCII 路径（实测中文目录会乱码）。
            $body = Expand-HostCleanSqliteParameters -Sql $Sql -Parameters $Parameters
            if ($Mode -eq 'exec') {
                # sqlite3 每次调用是独立连接，changes() 必须与写入同批取回。
                $body = $body.TrimEnd()
                if (-not $body.EndsWith(';')) { $body = $body + ';' }
                $body = $body + "`nSELECT changes() AS changes;"
            }
        }
        [IO.File]::WriteAllText($temp, $body, (New-Object System.Text.UTF8Encoding($false)))

        $argv = @()
        if ($Mode -eq 'query') {
            $argv += '-json'
            $argv += '-readonly'
        } else {
            $argv += '-cmd'
            $argv += '.timeout 5000'
            if ($Mode -eq 'exec') { $argv += '-json' }
        }
        $argv += $Database
        $argv += ('.read "' + $temp.Replace('"', '""') + '"')

        # PS 5.1 在 ErrorActionPreference=Stop 下会把原生命令的 stderr 变成
        # 终止错误，必须在调用点局部降级，否则拿不到退出码与错误文本。
        $savedPreference = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $out = & $Command @argv 2>&1
            $code = $LASTEXITCODE
        } finally {
            $ErrorActionPreference = $savedPreference
        }
        $text = (@($out) -join "`n").Trim()

        if ($code -ne 0) {
            $result.error = $text
            if ($text -match 'locked|busy') { $result.busy = $true }
            return $result
        }
        if ($Mode -eq 'query' -or $Mode -eq 'exec') {
            if ($text -eq '') {
                $result.rows = @()
            } else {
                try {
                    # ConvertFrom-Json 在 PS 5.1 会把 JSON 数组当作单个对象发出，
                    # 直接套 @() 会得到「一个元素是数组」的嵌套结构；先接值再展开。
                    $decoded = ConvertFrom-Json -InputObject $text
                    $parsed = @($decoded)
                    if ($Mode -eq 'query') {
                        $result.rows = $parsed
                    } elseif ($parsed.Count -gt 0 -and $null -ne $parsed[0].PSObject.Properties['changes']) {
                        $result.changes = [int]$parsed[0].changes
                    }
                } catch {
                    $result.error = 'sqlite3 输出不可解析：' + $text
                    return $result
                }
            }
        }
        $result.ok = $true
        return $result
    } finally {
        Remove-Item -LiteralPath $temp -Force -ErrorAction SilentlyContinue
    }
}

function Invoke-HostCleanSqliteRun {
    param(
        [string]$Mode,
        [string]$Database,
        [string]$Sql = '',
        [object[]]$Parameters = @(),
        [string]$ScriptPath = '',
        $Accessor = $null
    )

    if ([string]::IsNullOrWhiteSpace($Database)) {
        return [pscustomobject]@{ ok = $false; rows = @(); changes = 0; error = '数据库路径为空'; busy = $false }
    }
    if ($null -eq $Accessor) { $Accessor = Get-HostCleanSqliteAccessor }
    if ($null -eq $Accessor) {
        return [pscustomobject]@{ ok = $false; rows = @(); changes = 0; error = '无可用 sqlite 访问器（sqlite3 / node:sqlite / bun:sqlite 均不可用）'; busy = $false }
    }
    if ($Accessor.kind -eq 'sqlite3') {
        return Invoke-HostCleanSqlite3Run -Command ([string]$Accessor.command) -Mode $Mode -Database $Database `
            -Sql $Sql -Parameters $Parameters -ScriptPath $ScriptPath
    }
    return Invoke-HostCleanSqliteHelperRun -Command ([string]$Accessor.command) -Helper ([string]$Accessor.helper) `
        -Mode $Mode -Database $Database -Sql $Sql -Parameters $Parameters -ScriptPath $ScriptPath
}

function Get-HostCleanSqliteAccessor {
    param([switch]$Refresh)

    if ($Refresh) {
        $script:HostCleanAppAccessorProbed = $false
        $script:HostCleanAppAccessor = $null
    }
    if ($script:HostCleanAppAccessorProbed) { return $script:HostCleanAppAccessor }
    $script:HostCleanAppAccessorProbed = $true

    $helper = Get-HostCleanAppHelperPath
    if (-not (Test-Path -LiteralPath $helper)) { return $null }

    $sqlite3 = @(Get-Command sqlite3 -CommandType Application -ErrorAction SilentlyContinue) | Select-Object -First 1
    if ($null -ne $sqlite3) {
        $script:HostCleanAppAccessor = [pscustomobject]@{ kind = 'sqlite3'; command = [string]$sqlite3.Source; helper = $helper }
        return $script:HostCleanAppAccessor
    }

    # node / bun 的探测直接跑一次 helper（:memory: 库），把「命令在但模块不可用」
    # 与「命令不在」分开：只测命令存在会让缺 node:sqlite 的运行时被误选。
    foreach ($runtime in @(
            [pscustomobject]@{ kind = 'node'; name = 'node' },
            [pscustomobject]@{ kind = 'bun'; name = 'bun' }
        )) {
        $cmd = @(Get-Command $runtime.name -CommandType Application -ErrorAction SilentlyContinue) | Select-Object -First 1
        if ($null -eq $cmd) { continue }
        $probe = Invoke-HostCleanSqliteHelperRun -Command ([string]$cmd.Source) -Helper $helper -Mode 'query' `
            -Database ':memory:' -Sql 'SELECT 1 AS ok'
        if ($probe.ok) {
            $script:HostCleanAppAccessor = [pscustomobject]@{ kind = [string]$runtime.kind; command = [string]$cmd.Source; helper = $helper }
            return $script:HostCleanAppAccessor
        }
    }

    return $null
}

function Invoke-HostCleanSqliteQuery {
    param(
        [string]$Database,
        [string]$Sql,
        [object[]]$Parameters = @(),
        $Accessor = $null
    )

    $run = Invoke-HostCleanSqliteRun -Mode 'query' -Database $Database -Sql $Sql -Parameters $Parameters -Accessor $Accessor
    if (-not $run.ok) { throw $run.error }
    return @($run.rows)
}

function Invoke-HostCleanSqliteExec {
    param(
        [string]$Database,
        [string]$Sql,
        [object[]]$Parameters = @(),
        $Accessor = $null
    )

    return Invoke-HostCleanSqliteRun -Mode 'exec' -Database $Database -Sql $Sql -Parameters $Parameters -Accessor $Accessor
}

function Invoke-HostCleanSqliteScript {
    param(
        [string]$Database,
        [string]$Path,
        $Accessor = $null
    )

    return Invoke-HostCleanSqliteRun -Mode 'script' -Database $Database -ScriptPath $Path -Accessor $Accessor
}

function Invoke-HostCleanAppRollback {
    param(
        [string]$Database,
        [string]$Path,
        $Accessor = $null
    )

    # 回滚脚本由适配器在 apply 时生成；此处只负责按其原样重放（不复述回滚语义）。
    $run = Invoke-HostCleanSqliteScript -Database $Database -Path $Path -Accessor $Accessor
    $result = [pscustomobject]@{ ok = $false; error = ''; busy = $false }
    if ($null -ne $run) {
        $result.ok = [bool]$run.ok
        $result.error = [string]$run.error
        $result.busy = [bool]$run.busy
    }
    return $result
}

function Get-HostCleanAppAdapterRoot {
    param([string]$AdapterRoot = '')

    if (-not [string]::IsNullOrWhiteSpace($AdapterRoot)) { return [IO.Path]::GetFullPath($AdapterRoot) }
    return [IO.Path]::GetFullPath((Join-Path (Split-Path -Parent $PSScriptRoot) 'app'))
}

function Get-HostCleanAppAdapterPath {
    param([string]$Tool, [string]$AdapterRoot = '')

    # target 直接参与路径拼接：小写标识校验同时是路径穿越的防线。
    if ($Tool -cnotmatch '^[a-z0-9][a-z0-9-]*$') { return '' }
    $root = Get-HostCleanAppAdapterRoot -AdapterRoot $AdapterRoot
    $path = Join-Path $root ($Tool + '.ps1')
    if (-not (Test-Path -LiteralPath $path)) { return '' }
    return [IO.Path]::GetFullPath($path)
}

function Test-HostCleanAppAdapterContract {
    param([string]$Tool, [string]$AdapterRoot = '')

    $result = [pscustomobject]@{ ok = $false; path = ''; missing = @(); reason = '' }
    $path = Get-HostCleanAppAdapterPath -Tool $Tool -AdapterRoot $AdapterRoot
    if ($path -eq '') {
        $result.reason = '未知适配器：' + $Tool
        return $result
    }
    $result.path = $path

    . $path
    $missing = New-Object System.Collections.ArrayList
    foreach ($fn in $script:HostCleanAppContractFunctions) {
        $cmd = Get-Command $fn -CommandType Function -ErrorAction SilentlyContinue
        if ($null -eq $cmd) {
            [void]$missing.Add($fn)
            continue
        }
        # 同名函数可能来自外层作用域：能取到定义文件时必须指向本适配器。
        $file = ''
        try { $file = [string]$cmd.ScriptBlock.File } catch { $file = '' }
        if ($file -ne '' -and ([IO.Path]::GetFullPath($file) -ne $path)) {
            [void]$missing.Add($fn)
        }
    }
    $result.missing = $missing.ToArray()
    $result.ok = ($result.missing.Count -eq 0)
    if (-not $result.ok) {
        $result.reason = '适配器契约不完整（缺 ' + ($result.missing -join '、') + '）'
    }
    return $result
}

function Invoke-HostCleanAppReclaim {
    param(
        $Candidate,
        [hashtable]$Config = @{},
        [datetime]$Now = (Get-Date),
        [string]$Profile = 'apply',
        [string]$RollbackDir = '',
        [string]$AdapterRoot = ''
    )

    $tool = [string]$Candidate.target
    $actionId = [string]$Candidate.param
    $out = [pscustomobject]@{
        status          = 'failed'
        reason          = ''
        reclaimed_bytes = [long]0
        candidates      = 0
        applied         = 0
        skipped         = 0
        failed          = 0
        rollback_path   = ''
        app             = [ordered]@{
            tool     = $tool
            action   = $actionId
            accessor = ''
            evidence = [ordered]@{}
            items    = @()
        }
    }

    $adapterPath = Get-HostCleanAppAdapterPath -Tool $tool -AdapterRoot $AdapterRoot
    if ($adapterPath -eq '') {
        $out.reason = '未知适配器：' + $tool
        return $out
    }

    try {
        # 适配器只在本次调用的函数作用域内 dot-source：函数定义随作用域回收，
        # 多个应用条目同批运行时不会互相覆盖。
        . $adapterPath

        $missing = New-Object System.Collections.ArrayList
        foreach ($fn in $script:HostCleanAppContractFunctions) {
            if (-not (Get-Command $fn -CommandType Function -ErrorAction SilentlyContinue)) {
                [void]$missing.Add($fn)
            }
        }
        if ($missing.Count -gt 0) {
            $out.reason = '适配器契约不完整（缺 ' + ($missing -join '、') + '）'
            return $out
        }

        $actions = @(Get-AppActions)
        $match = @($actions | Where-Object { $null -ne $_ -and [string]$_.id -eq $actionId })
        if ($match.Count -eq 0) {
            $out.reason = '未知动作：' + $tool + '/' + $actionId
            return $out
        }

        $accessor = Get-HostCleanSqliteAccessor
        $ageDays = 14
        if ($null -ne $Config -and $Config.ContainsKey('AgeDays')) { $ageDays = [int]$Config['AgeDays'] }
        $activeWindowDays = 7
        if ($null -ne $Config -and $Config.ContainsKey('AppActiveWindowDays')) {
            $activeWindowDays = [int]$Config['AppActiveWindowDays']
        }
        $database = ''
        if ($null -ne $Config -and $Config.ContainsKey('AppDatabase')) { $database = [string]$Config['AppDatabase'] }
        if ([string]::IsNullOrWhiteSpace($database)) {
            $database = [string](Get-HostCleanAppDefaultDatabase -Tool $tool)
        }

        $context = @{
            tool               = $tool
            action             = $actionId
            database           = $database
            rollback_dir       = $RollbackDir
            rollback_path      = ''
            now                = $Now
            age_days           = $ageDays
            active_window_days = $activeWindowDays
            profile            = $Profile
            accessor           = $(if ($null -ne $accessor) { [string]$accessor.kind } else { '' })
            data_dir           = $(if ($null -ne $Config -and $Config.ContainsKey('DataRoot')) { [string]$Config['DataRoot'] } else { '' })
        }
        $out.app.accessor = [string]$context.accessor

        $found = Get-AppCandidates -Action $actionId -Context $context
        $items = @()
        if ($null -ne $found -and $null -ne $found.candidates) { $items = @($found.candidates) }
        if ($null -ne $found -and $null -ne $found.evidence) { $out.app.evidence = $found.evidence }
        $out.candidates = $items.Count
        $out.app.items = $items

        if ($Profile -eq 'report-only') {
            $out.status = 'retained'
            if ($items.Count -eq 0) {
                $out.reason = '只读档（report-only）：无候选'
            } else {
                $out.reason = '只读档（report-only）只出候选，不执行回收（候选 ' + $items.Count + ' 项）'
            }
            return $out
        }

        if ($items.Count -eq 0) {
            $out.status = 'retained'
            $out.reason = '无候选'
            return $out
        }

        $rollbackPath = ''
        if (-not [string]::IsNullOrWhiteSpace($RollbackDir)) {
            if (-not (Test-Path -LiteralPath $RollbackDir)) {
                [void](New-Item -ItemType Directory -Path $RollbackDir -Force)
            }
            $rollbackPath = Join-Path $RollbackDir ($Now.ToString('yyyyMMdd-HHmmss') + '-' + $tool + '-' + $actionId + '.sql')
            $context.rollback_path = $rollbackPath
        }

        $run = Invoke-AppAction -Action $actionId -Candidates $items -Context $context

        $applied = 0
        $skipped = 0
        $failed = 0
        if ($null -ne $run) {
            $applied = [int]$run.applied
            $skipped = [int]$run.skipped
            $failed = [int]$run.failed
            $out.reclaimed_bytes = [long]$run.reclaimed_bytes
            if (-not [string]::IsNullOrWhiteSpace([string]$run.reason)) { $out.reason = [string]$run.reason }
            if (-not [string]::IsNullOrWhiteSpace([string]$run.rollback_path)) {
                $out.rollback_path = [string]$run.rollback_path
            } elseif ($rollbackPath -ne '' -and (Test-Path -LiteralPath $rollbackPath)) {
                $out.rollback_path = $rollbackPath
            }
        } else {
            $failed = $items.Count
            $out.reason = '适配器未返回执行结果'
        }

        $out.skipped = $skipped
        $out.failed = $failed
        $out.applied = $applied

        if ($failed -gt 0 -and $applied -gt 0) {
            $out.status = 'partial'
        } elseif ($failed -gt 0) {
            $out.status = 'failed'
        } elseif ($applied -gt 0) {
            $out.status = 'deleted'
        } elseif ($skipped -gt 0) {
            $out.status = 'skipped'
        } else {
            $out.status = 'retained'
        }

        $counts = '候选 ' + $items.Count + '，执行 ' + $applied + '，跳过 ' + $skipped + '，失败 ' + $failed
        if ([string]::IsNullOrWhiteSpace($out.reason)) {
            $out.reason = $counts
        } else {
            $out.reason = $out.reason + '（' + $counts + '）'
        }
        return $out
    } catch {
        $out.status = 'failed'
        $out.reason = '应用回收失败：' + $_.Exception.Message
        return $out
    }
}

function Get-HostCleanAppDefaultDatabase {
    param([string]$Tool)

    # 默认库位置属于适配器自己的事实；这里只给 opencode 一条兜底，
    # 其余工具由适配器在无 database 时自行报 failed。
    if ($Tool -eq 'opencode') {
        return (Join-Path (Join-Path (Join-Path $env:USERPROFILE '.local') 'share') 'opencode/opencode.db')
    }
    return ''
}
