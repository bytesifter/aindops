# ================================================================
# @component: and-localenv-govern/scripts/lib/probe
# @desc:      存活探针（liveness probe）——八路信号采集（单轮一次、缓存
#              复用）、三态判定（alive / orphan / undetermined）、分发器
#              marker 白名单（固定相对位置定向探测）。
#              只读观测通道：不产生清理候选、不进清理执行器；
#              探针自身失败一律降级为 undetermined，[禁止] 判 orphan。
# @type:      impl
# ================================================================

# 八路路由名是单一权威：采集器表、判定层与报告都引用本清单。
$script:HostCleanProbeRoutes = @(
    'process',
    'path',
    'npm-global',
    'registry-uninstall',
    'install-dirs',
    'user-assist',
    'mui-cache',
    'app-switched'
)

# 路由名清单的唯一读取入口：测试与调用方 [禁止] 自行抄写八路名单。
function Get-HostCleanProbeRouteNames {
    return ,@($script:HostCleanProbeRoutes)
}

function ConvertTo-HostCleanRot13 {
    param([string]$Text)

    if ([string]::IsNullOrEmpty($Text)) { return $Text }
    $chars = $Text.ToCharArray()
    for ($i = 0; $i -lt $chars.Length; $i++) {
        $c = $chars[$i]
        if ($c -ge 'a' -and $c -le 'z') {
            $chars[$i] = [char](((([int]$c) - 97 + 13) % 26) + 97)
        } elseif ($c -ge 'A' -and $c -le 'Z') {
            $chars[$i] = [char](((([int]$c) - 65 + 13) % 26) + 65)
        }
    }
    return -join $chars
}

function ConvertTo-HostCleanProbeToken {
    param($Value)

    $text = ([string]$Value).Trim().ToLowerInvariant()
    return $text.Replace('/', '\')
}

# 默认采集器表：route -> scriptblock（返回原始字符串集合）。
# 任何一路抛错都由 Get-HostCleanLivenessSignals 捕获并记 failed，
# 采集器自身不吞错——「查不到」与「查不了」必须由上层区分。
function Get-HostCleanProbeCollectors {
    return @{
        'process' = {
            @(Get-Process -ErrorAction SilentlyContinue | ForEach-Object { [string]$_.ProcessName })
        }
        'path' = {
            # [IO.Directory]::GetFiles 直返 string[]：Get-ChildItem 的 provider
            # 包装与数组 += 逐项追加（O(n²)）在本机 ~30 个 PATH 目录（1 万+
            # 文件）上实测合计 ~2.8 秒，是八路里最贵的一路。
            $names = New-Object System.Collections.Generic.List[string]
            foreach ($dir in @(($env:PATH -split ';'))) {
                if ([string]::IsNullOrWhiteSpace($dir)) { continue }
                $expanded = [Environment]::ExpandEnvironmentVariables($dir)
                if (-not (Test-Path -LiteralPath $expanded -PathType Container)) { continue }
                foreach ($f in [IO.Directory]::GetFiles($expanded)) {
                    $names.Add([IO.Path]::GetFileNameWithoutExtension($f))
                }
            }
            return $names
        }
        'npm-global' = {
            # [禁止] 派生 `npm ls -g` 子进程：node 启动实测 ~1 秒且方差大（±0.5 s），
            # 是整轮探针耗时与波动的最大来源。npm.cmd 所在目录即全局 prefix
            # （Windows 默认 %APPDATA%\npm，nvm-windows 为 nodejs 联接目录），
            # 直接枚举 <prefix>\node_modules 的包目录，得到同一份全局包清单。
            $npm = Get-Command npm -ErrorAction SilentlyContinue
            if ($null -eq $npm) { throw 'npm 不可用（未安装或不在 PATH）' }
            $prefix = Split-Path -Parent ([string]$npm.Source)
            $globalRoot = Join-Path $prefix 'node_modules'
            if (-not (Test-Path -LiteralPath $globalRoot -PathType Container)) {
                throw ('npm 全局 root 不存在（' + $globalRoot + '）')
            }
            $names = New-Object System.Collections.Generic.List[string]
            foreach ($entry in [IO.Directory]::GetDirectories($globalRoot)) {
                $leaf = Split-Path -Leaf $entry
                if ($leaf.StartsWith('@')) {
                    foreach ($sub in [IO.Directory]::GetDirectories($entry)) {
                        $names.Add($leaf + '\' + (Split-Path -Leaf $sub))
                    }
                } else {
                    $names.Add($leaf)
                }
            }
            return $names
        }
        'registry-uninstall' = {
            $names = @()
            $keys = @(
                'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall',
                'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall',
                'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall'
            )
            foreach ($key in $keys) {
                if (-not (Test-Path -LiteralPath $key)) { continue }
                foreach ($sub in @(Get-ChildItem -LiteralPath $key -ErrorAction SilentlyContinue)) {
                    $props = Get-ItemProperty -LiteralPath $sub.PSPath -ErrorAction SilentlyContinue
                    if ($null -eq $props) { continue }
                    $display = [string]$props.DisplayName
                    if (-not [string]::IsNullOrWhiteSpace($display)) { $names += $display }
                }
            }
            return $names
        }
        'install-dirs' = {
            $root = Join-Path $env:LOCALAPPDATA 'Programs'
            if (-not (Test-Path -LiteralPath $root -PathType Container)) { return @() }
            @(Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue | ForEach-Object { [string]$_.Name })
        }
        'user-assist' = {
            $names = @()
            $base = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist'
            if (-not (Test-Path -LiteralPath $base)) { return $names }
            foreach ($group in @(Get-ChildItem -LiteralPath $base -ErrorAction SilentlyContinue)) {
                $countPath = Join-Path $group.PSPath 'Count'
                if (-not (Test-Path -LiteralPath $countPath)) { continue }
                $props = Get-ItemProperty -LiteralPath $countPath -ErrorAction SilentlyContinue
                if ($null -eq $props) { continue }
                foreach ($p in $props.PSObject.Properties) {
                    if ($p.Name -like 'PS*') { continue }
                    $names += (ConvertTo-HostCleanRot13 -Text $p.Name)
                }
            }
            return $names
        }
        'mui-cache' = {
            $key = 'HKCU:\Software\Classes\Local Settings\Software\Microsoft\Windows\Shell\MuiCache'
            if (-not (Test-Path -LiteralPath $key)) { return @() }
            $props = Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
            if ($null -eq $props) { return @() }
            $names = @()
            foreach ($p in $props.PSObject.Properties) {
                if ($p.Name -like 'PS*') { continue }
                $names += $p.Name
            }
            return $names
        }
        'app-switched' = {
            $key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\FeatureUsage\AppSwitched'
            if (-not (Test-Path -LiteralPath $key)) { return @() }
            $props = Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
            if ($null -eq $props) { return @() }
            $names = @()
            foreach ($p in $props.PSObject.Properties) {
                if ($p.Name -like 'PS*') { continue }
                $names += $p.Name
            }
            return $names
        }
    }
}

# 采集契约：单轮调用一次（npm 路实测 ~966 ms，占八路 73%），返回值由全部
# 被扫目录复用。每路返回 route / ok / hits / error 四字段：ok=false 时
# error 必填且该路不计入「无命中」——失败与无命中分账是降级语义的输入。
function Get-HostCleanLivenessSignals {
    param([hashtable]$Collectors = @{})

    if ($Collectors.Count -eq 0) { $Collectors = Get-HostCleanProbeCollectors }

    $signals = [ordered]@{}
    foreach ($route in $script:HostCleanProbeRoutes) {
        $entry = [ordered]@{
            route = $route
            ok    = $true
            hits  = @()
            error = ''
        }
        $collector = $Collectors[$route]
        if ($null -eq $collector) {
            $entry.ok = $false
            $entry.error = '采集器缺失'
        } else {
            try {
                $raw = @(& $collector)
                # HashSet 序数去重替代 Sort-Object -Unique：token 已统一小写，
                # culture 排序对万级 token（path 路）实测秒级开销，纯浪费。
                $tokenSet = [System.Collections.Generic.HashSet[string]]::new()
                foreach ($item in $raw) {
                    if ($null -eq $item) { continue }
                    $token = ConvertTo-HostCleanProbeToken -Value $item
                    if ($token -ne '') { [void]$tokenSet.Add($token) }
                }
                $entry.hits = @($tokenSet)
            } catch {
                $entry.ok = $false
                $entry.error = [string]$_.Exception.Message
            }
        }
        $signals[$route] = [pscustomobject]@{
            route = [string]$entry.route
            ok    = [bool]$entry.ok
            hits  = @($entry.hits)
            error = [string]$entry.error
        }
    }
    return $signals
}

# 八路合并为单一 token 集合（判定层与测试共用）。
function Get-HostCleanProbeTokens {
    param($Signals)

    $tokens = @()
    foreach ($route in $script:HostCleanProbeRoutes) {
        $s = $Signals[$route]
        if ($null -eq $s -or -not $s.ok) { continue }
        $tokens += @($s.hits)
    }
    return @($tokens | Sort-Object -Unique)
}

# marker 白名单：可枚举、固定相对位置、定向读取（单文件 + Test-Path），
# [禁止] 递归读取目录内容。命中即回填出处字符串；出处含分发器名
# （arkcli / teamai），报告据此计算「该目录是 N 个分发器的检测点」。
function Get-HostCleanLivenessMarkers {
    param([string]$Path)

    $markers = @()
    if ([string]::IsNullOrWhiteSpace($Path)) { return $markers }
    if (-not (Test-Path -LiteralPath $Path -PathType Container)) { return $markers }

    # arkcli 托管清单：<dir>\skills\.arkcli-managed-skills.json
    $managed = Join-Path $Path 'skills\.arkcli-managed-skills.json'
    if (Test-Path -LiteralPath $managed -PathType Leaf) {
        $markers += 'skills\.arkcli-managed-skills.json (arkcli)'
    }

    # teamai 分发 skill 目录：<dir>\skills\teamai
    $distributed = Join-Path $Path 'skills\teamai'
    if (Test-Path -LiteralPath $distributed -PathType Container) {
        $markers += 'skills\teamai (teamai)'
    }

    # teamai hooks 标记：<dir>\settings.json 定向读取（单文件，不递归）
    $settings = Join-Path $Path 'settings.json'
    if (Test-Path -LiteralPath $settings -PathType Leaf) {
        try {
            $text = Get-Content -LiteralPath $settings -Raw -Encoding UTF8
            if ($text -match '\[teamai\] Hook dispatch') {
                $markers += 'settings.json [teamai] Hook dispatch (teamai)'
            }
        } catch { }
    }

    # teamai 自身宿主布局：<dir>\state.json + <dir>\bin（单一文件不足以定性，
    # 组合成安装布局签名，避免把同名通用文件误当 marker）
    $state = Join-Path $Path 'state.json'
    $binDir = Join-Path $Path 'bin'
    if ((Test-Path -LiteralPath $state -PathType Leaf) -and (Test-Path -LiteralPath $binDir -PathType Container)) {
        $markers += 'state.json+bin layout (teamai)'
    }

    return $markers
}

# 三态判定：任一路命中 → alive；存在失败路 → undetermined（附失败路由）；
# 八路全空且命中 marker → orphan（附 marker 出处）；八路全空无 marker →
# undetermined。失败态优先于「无 marker」态；命中态优先于失败态（命中即
# 证明活着，失败路由仍随结果透出供报告记账）。
function Get-HostCleanLivenessVerdict {
    param(
        [string]$Path,
        $Signals,
        [string]$DirName = ''
    )

    $leaf = Split-Path -Leaf $Path
    $name = if (-not [string]::IsNullOrWhiteSpace($DirName)) { $DirName } else { $leaf }
    $name = $name.Trim().ToLowerInvariant()
    $name = $name.TrimStart('.')
    $name = $name.Replace('/', '\')

    $hitRoutes = @()
    $failedRoutes = @()
    if ($null -ne $Signals) {
        # 子串匹配按路由拼接缓存：家目录级 300+ 目录 × 1 万+ token 的逐 token
        # 正则是探针耗时大头（实测 ~6s），拼接后每目录每路由只做一次 IndexOf。
        # 缓存挂在 signals 对象的注记属性上，跨目录复用、不进序列化契约。
        $joinedProp = $Signals.PSObject.Properties['_joinedTokens']
        if ($null -eq $joinedProp) {
            $joined = @{}
            foreach ($route in $script:HostCleanProbeRoutes) {
                $s = $Signals[$route]
                $text = ''
                if ($null -ne $s -and $s.ok) { $text = (@($s.hits) -join "`n") }
                $joined[$route] = $text
            }
            $Signals | Add-Member -NotePropertyName '_joinedTokens' -NotePropertyValue $joined -Force
            $joined = $Signals.PSObject.Properties['_joinedTokens'].Value
        }
        else { $joined = $joinedProp.Value }

        foreach ($route in $script:HostCleanProbeRoutes) {
            $s = $Signals[$route]
            if ($null -eq $s) { continue }
            if (-not $s.ok) { $failedRoutes += $route; continue }
            # PowerShell 解析陷阱（本仓库实证）：[string] 强转与 .IndexOf、
            # -ge 连写进一个表达式时，强转作用于整个比较、结果恒真；
            # [必须] 拆成两条语句，先落变量再比较。
            $routeText = [string]$joined[$route]
            $hitIndex = $routeText.IndexOf($name, [StringComparison]::OrdinalIgnoreCase)
            if ($hitIndex -ge 0) { $hitRoutes += $route }
        }
    }

    # marker 短路：命中即 alive，marker 只在「无命中」时才有判定意义；
    # 家目录级 316 目录实测 marker 探测占数百毫秒，对命中目录探测是纯浪费。
    $markers = @()
    if ($hitRoutes.Count -eq 0) { $markers = @(Get-HostCleanLivenessMarkers -Path $Path) }

    $verdict = 'undetermined'
    $reason = ''
    if ([string]::IsNullOrWhiteSpace($name)) {
        $verdict = 'undetermined'
        $reason = '目录名不足以判定'
    } elseif ($hitRoutes.Count -gt 0) {
        $verdict = 'alive'
        $reason = '命中路由：' + ($hitRoutes -join '、')
    } elseif ($failedRoutes.Count -gt 0) {
        $verdict = 'undetermined'
        $reason = '探针失败路由：' + ($failedRoutes -join '、')
    } elseif ($markers.Count -gt 0) {
        $verdict = 'orphan'
        $reason = '分发器 marker：' + ($markers -join '、')
    } else {
        $verdict = 'undetermined'
        $reason = '八路无命中且无已知分发器 marker'
    }

    return [pscustomobject]@{
        path           = $Path
        name           = $name
        verdict        = $verdict
        hit_routes     = @($hitRoutes)
        failed_routes  = @($failedRoutes)
        markers        = @($markers)
        reason         = $reason
    }
}
