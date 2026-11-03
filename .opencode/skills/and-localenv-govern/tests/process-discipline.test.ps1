# ================================================================
# @component: and-localenv-govern/tests/process-discipline
# @desc:      测试载体契约——入口调用器的超时强杀、退出码透传、
#              输出捕获与「失败不留后台进程」；防止再次出现无界子进程孤儿。
# @type:      test
# ================================================================
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
. (Join-Path $here '_testlib.ps1')
. (Join-Path $here 'lib/entry.ps1')

$root = New-TestRoot 'process-discipline'
$utf8Bom = New-Object System.Text.UTF8Encoding($true)

$slow = Join-Path $root 'stub-slow.ps1'
[IO.File]::WriteAllText($slow, @(
        'Start-Sleep -Seconds 60',
        'exit 0',
        ''
    ) -join "`n", $utf8Bom)

$ok = Join-Path $root 'stub-ok.ps1'
[IO.File]::WriteAllText($ok, @(
        'Write-Output "STUB-OK"',
        'exit 0',
        ''
    ) -join "`n", $utf8Bom)

$fail = Join-Path $root 'stub-fail.ps1'
[IO.File]::WriteAllText($fail, @(
        'Write-Error "stub failure"',
        'exit 3',
        ''
    ) -join "`n", $utf8Bom)

Write-Host 'P1 超时强杀'

$res = Invoke-HostGovernEntry -ScriptPath $slow -TimeoutSeconds 1
Assert-True $res.timed_out 'P1.1 超时被判定'
Assert-True $res.killed 'P1.2 超时后执行强杀'
Assert-Equal -1 $res.code 'P1.3 超时判失败（退出码 -1）'
Assert-True ($res.duration_ms -lt 15000) ('P1.4 强杀在超时后 15 秒内完成（实际 ' + $res.duration_ms + ' ms）')
Assert-False (Test-HostGovernProcessAlive -ProcessId $res.pid) 'P1.5 被杀进程不再存活'
Start-Sleep -Milliseconds 300
Assert-False (Test-HostGovernProcessAlive -ProcessId $res.pid) 'P1.6 静置后仍无该进程残留'

Write-Host 'P2 正常退出与输出捕获'

$res = Invoke-HostGovernEntry -ScriptPath $ok -TimeoutSeconds 30
Assert-False $res.timed_out 'P2.1 正常退出不判超时'
Assert-Equal 0 $res.code 'P2.2 退出码透传为 0'
Assert-Match $res.stdout 'STUB-OK' 'P2.3 标准输出被捕获'
Assert-False (Test-HostGovernProcessAlive -ProcessId $res.pid) 'P2.4 正常退出后无进程残留'

Write-Host 'P3 非零退出码透传'

$res = Invoke-HostGovernEntry -ScriptPath $fail -TimeoutSeconds 30
Assert-Equal 3 $res.code 'P3.1 非零退出码被透传'
Assert-Match $res.output 'stub failure' 'P3.2 标准错误被捕获'

Write-Host 'P4 超时后不留本测试派生的孤儿'

$res = Invoke-HostGovernEntry -ScriptPath $slow -TimeoutSeconds 1
Start-Sleep -Milliseconds 500
$orphans = @(Get-HostGovernOrphanProcess -MatchPattern 'stub-slow')
Assert-Equal 0 $orphans.Count ('P4.1 强杀后无 stub-slow 进程残留（实际 ' + $orphans.Count + ' 个）')

Complete-Tests -Suite 'process-discipline'
