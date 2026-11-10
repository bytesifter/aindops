# ================================================================
# @component: and-localenv-govern/scripts/lib/special
# @desc:      特殊域机制实现——OS 专有对象按 catalog 参数列的专有标识分派。
#              每个处理器返回 { ok, reason, reclaimed_bytes }；判断（能否删）
#              由 clean 的门负责，本文件只做「按声明执行」并回报结果。
# @type:      impl
# ================================================================

if (-not (Get-Command Get-HostCleanSubtreeStat -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'scan.ps1')
}

function New-HostCleanSpecialResult {
    param([bool]$Ok, [string]$Reason = '', [long]$Reclaimed = 0, [string]$Status = '')
    return [pscustomobject]@{ ok = $Ok; reason = $Reason; reclaimed_bytes = [long]$Reclaimed; status = $Status }
}

function Get-HostCleanPathBytes {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path) -or $Path -eq '-') { return [long]0 }
    if (-not (Test-Path -LiteralPath $Path)) { return [long]0 }
    $stat = Get-HostCleanSubtreeStat -Path $Path -MaxEntries 50000
    return [long]$stat.bytes
}

function Invoke-HostCleanSpecial {
    param(
        [string]$Id,
        [string]$Target = '-',
        [bool]$Elevated = $false,
        [bool]$HighRisk = $false
    )

    switch ($Id) {
        'wu-cache' {
            $dir = Join-Path $env:WINDIR 'SoftwareDistribution\Download'
            if (-not (Test-Path -LiteralPath $dir)) { return New-HostCleanSpecialResult -Ok $true -Reason '目录不存在（no-op）' }
            $before = Get-HostCleanPathBytes -Path $dir
            foreach ($svc in @('wuauserv', 'bits')) {
                Stop-Service -Name $svc -Force -ErrorAction SilentlyContinue
            }
            Get-ChildItem -LiteralPath $dir -Force -ErrorAction SilentlyContinue |
                Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
            foreach ($svc in @('wuauserv', 'bits')) {
                Start-Service -Name $svc -ErrorAction SilentlyContinue
            }
            $after = Get-HostCleanPathBytes -Path $dir
            return New-HostCleanSpecialResult -Ok $true -Reclaimed ([long][Math]::Max(0, ($before - $after)))
        }
        'windows-old' {
            return New-HostCleanSpecialResult -Ok $false -Status 'skipped' -Reason '需交互式磁盘清理（v1 只报告）'
        }
        'delivery-optimization' {
            try {
                Import-Module DeliveryOptimization -ErrorAction Stop
            } catch {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason '缺少 DeliveryOptimization 模块'
            }
            $before = Get-HostCleanPathBytes -Path $Target
            try {
                Delete-DeliveryOptimizationCache -Force -ErrorAction Stop
            } catch {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason ('交付优化缓存清理失败：' + $_.Exception.Message)
            }
            $after = Get-HostCleanPathBytes -Path $Target
            return New-HostCleanSpecialResult -Ok $true -Reclaimed ([long][Math]::Max(0, ($before - $after)))
        }
        'hibernate-file' {
            $output = & powercfg.exe /h off 2>&1
            if ($LASTEXITCODE -ne 0) {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason ('powercfg 退出码 ' + $LASTEXITCODE)
            }
            return New-HostCleanSpecialResult -Ok $true
        }
        'recycle-bin' {
            # 当前用户视图下为空即视为 no-op：PS 5.1 的 Clear-RecycleBin 在空回收站上
            # 会抛「系统找不到指定的路径」，把这种环境噪声记成失败会污染证据。
            $items = -1
            try {
                $shell = New-Object -ComObject Shell.Application
                $items = @($shell.Namespace(0x0A).Items()).Count
            } catch {
                $items = -1
            }
            if ($items -eq 0) {
                return New-HostCleanSpecialResult -Ok $false -Status 'skipped' -Reason '回收站为空（no-op）'
            }
            try {
                Clear-RecycleBin -Force -ErrorAction Stop
            } catch {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason ('回收站清理失败：' + $_.Exception.Message)
            }
            return New-HostCleanSpecialResult -Ok $true
        }
        'wsl-vhdx-compact' {
            if ([string]::IsNullOrWhiteSpace($Target) -or $Target -eq '-') {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason '缺少虚拟磁盘路径'
            }
            if (-not (Test-Path -LiteralPath $Target)) {
                return New-HostCleanSpecialResult -Ok $true -Reason '虚拟磁盘不存在（no-op）'
            }
            if (-not (Get-Command Optimize-VHD -ErrorAction SilentlyContinue)) {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason '缺少 Hyper-V PowerShell 模块（Optimize-VHD）'
            }
            $before = (Get-Item -LiteralPath $Target -Force).Length
            & wsl.exe --shutdown 2>&1 | Out-Null
            try {
                Optimize-VHD -Path $Target -Mode Full -ErrorAction Stop
            } catch {
                return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason ('虚拟磁盘压缩失败：' + $_.Exception.Message)
            }
            $after = (Get-Item -LiteralPath $Target -Force).Length
            return New-HostCleanSpecialResult -Ok $true -Reclaimed ([long][Math]::Max(0, ($before - $after)))
        }
        default {
            return New-HostCleanSpecialResult -Ok $false -Status 'failed' -Reason ('未知特殊机制：' + $Id)
        }
    }
}
