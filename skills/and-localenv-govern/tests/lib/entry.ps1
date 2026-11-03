# ================================================================
# @component: and-localenv-govern/tests/lib/entry
# @desc:      测试用入口调用器——统一以 .NET Process 启动入口脚本，
#              超时（默认 120 秒）后 taskkill /T /F 连同子进程树强杀，
#              超时判失败（退出码 -1）并回显最后若干行 stdout/stderr。
#              目的：任何入口调用都不会留下后台孤儿进程。
#              说明：捕获用 ReadToEndAsync（入口只输出一行摘要 JSON），
#              墙钟上限保证异常输出不会无限增长。
# @type:      test
# ================================================================

function Quote-HostGovernArg {
    param([string]$Value)
    if ([string]::IsNullOrEmpty($Value)) { return '""' }
    if ($Value -match '[\s"]') {
        return '"' + ($Value -replace '"', '\"') + '"'
    }
    return $Value
}

function Get-HostGovernTail {
    param([string]$Text, [int]$Lines = 40)
    if ([string]::IsNullOrWhiteSpace($Text)) { return '' }
    $all = @($Text -split "`r?`n")
    if ($all.Count -le $Lines) { return ($all -join "`n") }
    return (($all[($all.Count - $Lines)..($all.Count - 1)]) -join "`n")
}

function Invoke-HostGovernEntry {
    param(
        [Parameter(Mandatory = $true)][string]$ScriptPath,
        [string[]]$Arguments = @(),
        [int]$TimeoutSeconds = 120,
        [int]$TailLines = 40
    )

    if (-not (Test-Path -LiteralPath $ScriptPath)) {
        throw ('入口脚本不存在：' + $ScriptPath)
    }

    $parts = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Quote-HostGovernArg $ScriptPath))
    foreach ($a in @($Arguments)) {
        $parts += (Quote-HostGovernArg ([string]$a))
    }

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = 'powershell.exe'
    $psi.Arguments = ($parts -join ' ')
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi

    $watch = [Diagnostics.Stopwatch]::StartNew()
    [void]$proc.Start()
    $pidValue = $proc.Id
    $outTask = $proc.StandardOutput.ReadToEndAsync()
    $errTask = $proc.StandardError.ReadToEndAsync()

    $timedOut = $false
    $killed = $false
    if (-not $proc.WaitForExit($TimeoutSeconds * 1000)) {
        $timedOut = $true
        # 连子进程树一起强杀：入口内部可能再起 powershell / cmd / robocopy。
        & taskkill.exe /T /F /PID $pidValue 2>&1 | Out-Null
        $killed = $true
        try { [void]$proc.WaitForExit(10000) } catch { }
        if (-not $proc.HasExited) {
            try { $proc.Kill() } catch { }
        }
    }
    try { $proc.WaitForExit() } catch { }
    $watch.Stop()

    $stdout = ''
    $stderr = ''
    try { $stdout = [string]$outTask.Result } catch { }
    try { $stderr = [string]$errTask.Result } catch { }

    $code = -1
    if (-not $timedOut) {
        try { $code = [int]$proc.ExitCode } catch { $code = -1 }
    }

    return [pscustomobject]@{
        code        = $code
        stdout      = (Get-HostGovernTail -Text $stdout -Lines $TailLines)
        stderr      = (Get-HostGovernTail -Text $stderr -Lines $TailLines)
        output      = ((Get-HostGovernTail -Text ($stdout + "`n" + $stderr) -Lines $TailLines)).Trim()
        timed_out   = $timedOut
        killed      = $killed
        pid         = $pidValue
        duration_ms = [int]$watch.ElapsedMilliseconds
    }
}

function Test-HostGovernProcessAlive {
    param([int]$ProcessId)
    if ($ProcessId -le 0) { return $false }
    $p = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
    return ($null -ne $p)
}

function Get-HostGovernOrphanProcess {
    param([string]$MatchPattern)

    # 按命令行过滤，只找本测试自身派生的进程，不受机器上其他 powershell 干扰。
    $found = New-Object System.Collections.ArrayList
    try {
        foreach ($p in @(Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" -ErrorAction Stop)) {
            if ([string]$p.CommandLine -match $MatchPattern) { [void]$found.Add($p) }
        }
    } catch { }
    return $found.ToArray()
}
