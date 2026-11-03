# ================================================================
# @component: and-localenv-govern/scripts/lib/migrate
# @desc:      迁移执行（migrate）——预检（空间 / 源子树 / 占用 / 目标盘）、
#              三机制执行器（配置改道 / 搬移加联接 / 厂商入口）、
#              对账（字节一致 + 原路径可达）、失败回滚与记账、
#              deny-list 地板、风险档 / 提权门、系统目录禁区校验。
#              只处理已过 scan 的候选。
#              迁移的失败面是「东西搬走了但程序找不到」，因此执行前
#              必须三段预检通过，对账不过一律回滚而不是保留半成品。
# @type:      impl
# ================================================================

if (-not (Get-Command Get-HostCleanSubtreeStat -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'scan.ps1')
}
if (-not (Get-Command Test-HostGovernSystemPath -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'catalog.ps1')
}
# deny-list 地板与路径比较由 cleaner 侧持有；迁移只复用判定，不复用执行。
if (-not (Get-Command Test-HostCleanDenied -ErrorAction SilentlyContinue)) {
    . (Join-Path $PSScriptRoot 'clean.ps1')
}

function ConvertTo-HostMigratePath {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return '' }
    if ($Path -eq '-') { return '-' }
    $expanded = [Environment]::ExpandEnvironmentVariables($Path)
    # 存在的路径归一为长路径：环境变量可能是 8.3 短路径，短 / 长混用会
    # 破坏「目标不在源子树内」的字符串前缀判定。
    if ($expanded -notmatch '[*?]') {
        $item = Get-Item -LiteralPath $expanded -Force -ErrorAction SilentlyContinue
        if ($null -ne $item) { $expanded = $item.FullName }
    }
    try { $expanded = [IO.Path]::GetFullPath($expanded) } catch { }
    return $expanded.TrimEnd('\', '/')
}

function Test-HostMigrateNested {
    param([string]$Source, [string]$Destination)

    $s = (ConvertTo-HostMigratePath -Path $Source).ToLowerInvariant()
    $d = (ConvertTo-HostMigratePath -Path $Destination).ToLowerInvariant()
    if ($s -eq '' -or $d -eq '') { return $false }
    if ($s -eq $d) { return $true }
    return ($d.StartsWith($s + '\') -or $s.StartsWith($d + '\'))
}

function Test-HostMigrateNetworkRoot {
    param([string]$Path)
    $root = ''
    try { $root = [IO.Path]::GetPathRoot($Path) } catch { return $true }
    if ([string]::IsNullOrWhiteSpace($root)) { return $true }
    return $root.StartsWith('\\')
}

function Get-HostMigrateSpace {
    param([string]$Destination)
    $root = [IO.Path]::GetPathRoot($Destination)
    if ([string]::IsNullOrWhiteSpace($root)) { throw '无法解析目标卷' }
    $drive = New-Object System.IO.DriveInfo($root)
    return [long]$drive.AvailableFreeSpace
}

function Test-HostMigrateSourceIdle {
    param([string]$Source, [int]$MaxProbe = 200)

    # 非破坏性占用探测：尝试以「不允许共享」打开前若干个文件。
    # 被独占打开的文件会立即失败；不做重命名，report-only 也保持只读。
    $count = 0
    foreach ($f in @(Get-ChildItem -LiteralPath $Source -Recurse -Force -File -ErrorAction SilentlyContinue)) {
        $count++
        if ($count -gt $MaxProbe) { break }
        $handle = $null
        try {
            $handle = [IO.File]::Open($f.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::None)
        } catch {
            return $false
        } finally {
            if ($null -ne $handle) { $handle.Dispose() }
        }
    }
    return $true
}

function Move-HostMigrateTree {
    param([string]$Source, [string]$Destination)

    $parent = Split-Path -Parent $Destination
    if (-not [string]::IsNullOrWhiteSpace($parent) -and -not (Test-Path -LiteralPath $parent)) {
        [void](New-Item -ItemType Directory -Path $parent -Force)
    }
    if (Test-Path -LiteralPath $Destination) { throw '目标已存在：' + $Destination }

    $srcRoot = [IO.Path]::GetPathRoot($Source)
    $dstRoot = [IO.Path]::GetPathRoot($Destination)
    if ($srcRoot -and $dstRoot -and $srcRoot -ieq $dstRoot) {
        # 同卷直接改目录项：不动数据，ACL 天然保留。
        [IO.Directory]::Move($Source, $Destination)
        return
    }

    # 跨卷：[必须] 用 /COPYALL 保留 ACL 与属性，/MOVE 负责删源。
    & robocopy.exe $Source $Destination /E /COPYALL /MOVE /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    $code = $LASTEXITCODE
    # robocopy 退出码 0–7 为成功（8 及以上才是失败）。
    if ($code -ge 8) { throw ('robocopy 失败，退出码 ' + $code) }
    if (Test-Path -LiteralPath $Source) { Remove-Item -LiteralPath $Source -Recurse -Force }
}

function New-HostMigrateLink {
    param([string]$Source, [string]$Destination)

    if (Test-Path -LiteralPath $Source) { throw '原路径仍存在，无法建立目录联接' }
    [void](New-Item -ItemType Junction -Path $Source -Target $Destination -ErrorAction Stop)
}

function Invoke-HostMigrateConfig {
    param($Entry, [string]$Destination)

    # param 语义：含 {destination} 的官方命令模板，或全大写环境变量名。
    $template = [string]$Entry.param
    if ([string]::IsNullOrWhiteSpace($template) -or $template -eq '-') {
        throw '配置改道缺少 param（命令模板或环境变量名）'
    }
    if ($template.Contains('{destination}')) {
        $command = $template.Replace('{destination}', $Destination)
        & cmd.exe /c $command 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { throw ('配置命令退出码 ' + $LASTEXITCODE + '：' + $command) }
        return
    }
    if ($template -match '^[A-Za-z_][A-Za-z0-9_]*$') {
        & cmd.exe /c ('setx ' + $template + ' "' + $Destination + '"') 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { throw ('环境变量写入失败（退出码 ' + $LASTEXITCODE + '）：' + $template) }
        return
    }
    throw '配置改道缺少可执行命令模板（param 应为含 {destination} 的命令或环境变量名）'
}

function Test-HostMigrateVerified {
    param($Entry, [string]$Source, [string]$Destination, [long]$ExpectedBytes)

    if (-not (Test-Path -LiteralPath $Destination)) {
        return @{ ok = $false; reason = '目标不存在' }
    }
    $destStat = Get-HostCleanSubtreeStat -Path $Destination
    if ([bool]$destStat.undetermined) {
        return @{ ok = $false; reason = '目标字节数不可判定' }
    }
    if ([long]$destStat.bytes -ne [long]$ExpectedBytes) {
        return @{ ok = $false; reason = ('字节不一致（源 ' + $ExpectedBytes + ' / 目标 ' + $destStat.bytes + '）') }
    }

    $sourceItem = Get-Item -LiteralPath $Source -Force -ErrorAction SilentlyContinue
    $mechanism = [string]$Entry.mechanism
    if ($mechanism -eq 'move-link') {
        if ($null -eq $sourceItem -or [string]$sourceItem.LinkType -ne 'Junction') {
            return @{ ok = $false; reason = '原路径不是可解析的目录联接' }
        }
        $target = ''
        try { $target = [string](@($sourceItem.Target)[0]) } catch { }
        if ([string]::IsNullOrWhiteSpace($target)) {
            return @{ ok = $false; reason = '目录联接无目标' }
        }
        if ((ConvertTo-HostMigratePath -Path $target).ToLowerInvariant() -ne (ConvertTo-HostMigratePath -Path $Destination).ToLowerInvariant()) {
            return @{ ok = $false; reason = '目录联接指向与目标不一致' }
        }
    } elseif ($mechanism -eq 'config-redirect') {
        # 配置改道的正确终态是「原位置不再有实体目录或链接」。
        if ($null -ne $sourceItem) {
            return @{ ok = $false; reason = '原位置仍存在（配置改道不应建实体或链接）' }
        }
    } elseif ($mechanism -eq 'official-relocate') {
        if ($null -ne $sourceItem -and [string]$sourceItem.LinkType -ne 'Junction') {
            return @{ ok = $false; reason = '厂商搬移后原路径不可达' }
        }
    }
    return @{ ok = $true; reason = '' }
}

function Invoke-HostMigrateRollback {
    param($Entry, [scriptblock]$ConfigRunner)

    $source = [string]$Entry.source
    $destination = [string]$Entry.destination

    # 1. 删重定向（只删链接本身，不跟入目标）
    $sourceItem = Get-Item -LiteralPath $source -Force -ErrorAction SilentlyContinue
    if ($null -ne $sourceItem) {
        if ([string]$sourceItem.LinkType -eq 'Junction' -or [string]$sourceItem.LinkType -eq 'SymbolicLink') {
            [IO.Directory]::Delete($source)
        } else {
            Remove-Item -LiteralPath $source -Recurse -Force
        }
    }

    # 2. 搬回
    if (Test-Path -LiteralPath $destination) {
        Move-HostMigrateTree -Source $destination -Destination $source
    }

    # 3. 配置还原（把配置指回原路径）
    if ([string]$Entry.rollback -eq 'restore-config') {
        if ($null -ne $ConfigRunner) {
            [void](& $ConfigRunner $Entry $source)
        } else {
            Invoke-HostMigrateConfig -Entry $Entry -Destination $source
        }
    }

    # 4. 复验：原路径恢复为实体目录
    $restored = Get-Item -LiteralPath $source -Force -ErrorAction SilentlyContinue
    return ($null -ne $restored -and [string]$restored.LinkType -ne 'Junction')
}

function Invoke-HostMigrate {
    param(
        $Candidates = @(),
        [hashtable]$Config = @{},
        [datetime]$Now = (Get-Date),
        [string]$Action = 'migrate',
        [string]$Profile = 'apply',
        [bool]$Elevated = $false,
        [bool]$HighRisk = $false,
        [string[]]$DenyList = @(),
        [scriptblock]$SpaceProbe = $null,
        [scriptblock]$Mover = $null,
        [scriptblock]$Linker = $null,
        [scriptblock]$ConfigRunner = $null,
        [scriptblock]$RelocateRunner = $null,
        [scriptblock]$Verifier = $null
    )

    if ($null -eq $Mover) { $Mover = { param($From, $To) Move-HostMigrateTree -Source $From -Destination $To } }
    if ($null -eq $Linker) { $Linker = { param($Source, $Destination) New-HostMigrateLink -Source $Source -Destination $Destination } }
    if ($null -eq $Verifier) { $Verifier = { param($Entry, $Source, $Destination, $ExpectedBytes) Test-HostMigrateVerified -Entry $Entry -Source $Source -Destination $Destination -ExpectedBytes $ExpectedBytes } }
    if ($null -eq $SpaceProbe) { $SpaceProbe = { param($Destination) Get-HostMigrateSpace -Destination $Destination } }

    $actions = New-Object System.Collections.ArrayList
    $totals = [ordered]@{ migrated = 0; retained = 0; skipped = 0; rolled_back = 0; failed = 0 }

    foreach ($cand in @($Candidates)) {
        if ($null -eq $cand) { continue }

        $source = [string]$cand.source
        if ([string]::IsNullOrWhiteSpace($source)) { $source = [string]$cand.target }
        $destination = [string]$cand.destination
        $mechanism = [string]$cand.mechanism

        $precheck = [pscustomobject]@{
            space_ok              = $null
            space_available_bytes = [long]0
            space_required_bytes  = [long]0
            destination_ok        = $null
            source_idle           = $null
            nested_ok             = $null
        }
        $itemAction = [pscustomobject]@{
            domain      = [string]$cand.domain
            scope       = [string]$cand.scope
            source      = $source
            target      = $source
            destination = $destination
            mechanism   = $mechanism
            param       = [string]$cand.param
            verify      = [string]$cand.verify
            rollback    = [string]$cand.rollback
            risk        = [string]$cand.risk
            status      = 'skipped'
            reason      = ''
            moved_bytes = [long]0
            precheck    = $precheck
        }

        # 动作门：迁移执行器只处理 migrate。
        if ([string]$Action -ne 'migrate') {
            $itemAction.reason = '动作门：当前动作不是 migrate，迁移执行器不执行搬移'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        # 三道执行门只在非只读档生效：report-only 不执行任何动作，仍需给逐条预检结论，
        # 门交给 apply 档强制（与 clean 侧「只读档不执行」同义）。
        $executing = ($Profile -ne 'report-only')

        # deny-list 地板：命中的目标无论是否在 catalog 内都强制跳过（删除与迁移共用）。
        if ($executing -and (Test-HostCleanDenied -Target $source -DenyList $DenyList)) {
            $itemAction.reason = 'deny-list 命中，强制跳过'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        # 系统目录禁区：宁可在入口前拒收，也不碰系统目录。
        if (Test-HostGovernSystemPath -Path $source) {
            $itemAction.reason = '系统目录禁迁移：' + $source
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        # 风险档：high 默认只建议，需声明显式开启后才执行。
        if ($executing -and [string]$cand.risk -eq 'high' -and -not $HighRisk) {
            $itemAction.reason = '高风险档默认只建议（high_risk 未开启）'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        # 提权门：无管理员权限时需提权条目降级为只报告。
        if ($executing -and [string]$cand.elevated -eq 'yes' -and -not $Elevated) {
            $itemAction.reason = '无管理员权限，降级为只报告'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        if ([string]::IsNullOrWhiteSpace($destination) -or $destination -eq '-') {
            $itemAction.reason = '目标为空（条目未声明 destination）'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }
        $destination = ConvertTo-HostMigratePath -Path $destination
        $itemAction.destination = $destination

        if (Test-HostMigrateNetworkRoot -Path $destination) {
            $precheck.destination_ok = $false
            $itemAction.status = 'retained'
            $itemAction.reason = '目标盘不可用（网络盘或无法解析卷）'
            [void]$actions.Add($itemAction)
            $totals.retained++
            continue
        }

        $nested = Test-HostMigrateNested -Source $source -Destination $destination
        $precheck.nested_ok = -not $nested
        if ($nested) {
            $itemAction.reason = '目标在源子树内（或与源相同），拒收'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        $stat = Get-HostCleanSubtreeStat -Path $source
        if (-not $stat.exists) {
            $itemAction.reason = '不存在（no-op）'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }
        if ([bool]$stat.undetermined) {
            $itemAction.reason = '未判定（' + [string]$stat.reason + '），不搬移'
            [void]$actions.Add($itemAction)
            $totals.skipped++
            continue
        }

        $expected = [long]$stat.bytes
        $required = [long][Math]::Ceiling($expected * 1.1)
        $available = [long]0
        try {
            $available = [long](& $SpaceProbe $destination)
            $precheck.destination_ok = $true
        } catch {
            $precheck.destination_ok = $false
        }
        $precheck.space_available_bytes = $available
        $precheck.space_required_bytes = $required
        $precheck.space_ok = ($available -ge $required)
        $precheck.source_idle = Test-HostMigrateSourceIdle -Source $source

        if (-not $precheck.destination_ok) {
            $itemAction.status = 'retained'
            $itemAction.reason = '目标盘不可用（无法读取可用空间）'
            [void]$actions.Add($itemAction)
            $totals.retained++
            continue
        }
        if (-not $precheck.space_ok) {
            $itemAction.status = 'retained'
            $itemAction.reason = '空间不足（可用 ' + $available + ' 字节 < 需求 ' + $required + ' 字节）'
            [void]$actions.Add($itemAction)
            $totals.retained++
            continue
        }
        if (-not $precheck.source_idle) {
            $itemAction.status = 'retained'
            $itemAction.reason = '源被占用（存在独占打开的文件），不搬移'
            [void]$actions.Add($itemAction)
            $totals.retained++
            continue
        }
        if ((Test-Path -LiteralPath $destination) -and @(Get-ChildItem -LiteralPath $destination -Force -ErrorAction SilentlyContinue).Count -gt 0) {
            $itemAction.status = 'retained'
            $itemAction.reason = '目标已存在且非空，不覆盖'
            [void]$actions.Add($itemAction)
            $totals.retained++
            continue
        }

        if ($Profile -eq 'report-only') {
            $itemAction.status = 'retained'
            $itemAction.reason = '只读档（report-only），预检通过但未搬移'
            [void]$actions.Add($itemAction)
            $totals.retained++
            continue
        }

        $moved = $false
        try {
            if ($mechanism -eq 'config-redirect') {
                & $Mover $source $destination
                $moved = $true
                if ($null -ne $ConfigRunner) {
                    [void](& $ConfigRunner $itemAction $destination)
                } else {
                    Invoke-HostMigrateConfig -Entry $itemAction -Destination $destination
                }
            } elseif ($mechanism -eq 'move-link') {
                & $Mover $source $destination
                $moved = $true
                & $Linker $source $destination
            } elseif ($mechanism -eq 'official-relocate') {
                if ($null -eq $RelocateRunner) {
                    throw '厂商搬移入口未接入执行器（official-relocate）'
                }
                [void](& $RelocateRunner $itemAction $destination)
                if (Test-Path -LiteralPath $source) {
                    throw '厂商搬移入口返回成功但原路径仍存在'
                }
                $moved = $true
            } else {
                throw ('机制不在迁移闭集：' + $mechanism)
            }
        } catch {
            $executeError = $_.Exception.Message
            if (-not $moved) {
                $itemAction.status = 'failed'
                $itemAction.reason = '迁移执行失败：' + $executeError
                [void]$actions.Add($itemAction)
                $totals.failed++
                continue
            }
            # 数据已动但配置 / 联接没成：必须回滚，不留半成品。
            try {
                $rolledBack = Invoke-HostMigrateRollback -Entry $itemAction -ConfigRunner $ConfigRunner
            } catch {
                $rolledBack = $false
            }
            if ($rolledBack) {
                $itemAction.status = 'rolled_back'
                $itemAction.reason = '已回滚（执行失败：' + $executeError + '）'
                $totals.rolled_back++
            } else {
                $itemAction.status = 'failed'
                $itemAction.reason = '回滚失败，保留现场：' + $executeError
                $totals.failed++
            }
            [void]$actions.Add($itemAction)
            continue
        }

        $verifyResult = & $Verifier $itemAction $source $destination $expected
        if ($null -ne $verifyResult -and [bool]$verifyResult.ok) {
            $itemAction.status = 'migrated'
            $itemAction.reason = '对账通过（' + [string]$itemAction.verify + '）'
            $itemAction.moved_bytes = $expected
            [void]$actions.Add($itemAction)
            $totals.migrated++
            continue
        }

        $verifyReason = '对账失败'
        if ($null -ne $verifyResult -and -not [string]::IsNullOrWhiteSpace([string]$verifyResult.reason)) {
            $verifyReason = '对账失败：' + [string]$verifyResult.reason
        }
        try {
            $rolledBack = Invoke-HostMigrateRollback -Entry $itemAction -ConfigRunner $ConfigRunner
        } catch {
            $rolledBack = $false
        }
        if ($rolledBack) {
            $itemAction.status = 'rolled_back'
            $itemAction.reason = '已回滚（' + $verifyReason + '）'
            $totals.rolled_back++
        } else {
            $itemAction.status = 'failed'
            $itemAction.reason = '回滚失败，保留现场（' + $verifyReason + '）'
            $totals.failed++
        }
        [void]$actions.Add($itemAction)
    }

    return [pscustomobject]@{
        actions = $actions.ToArray()
        totals  = $totals
    }
}
