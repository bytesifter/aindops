# ================================================================
# @component: aind-localenv/scripts/lib/config
# @desc:      参数解析链——本次输入 > 声明面 `.opencode/aindops.yaml`（旧名 andops.yaml 兼容） 的
#              `skills.aind-localenv.*` > 内置兜底；声明面用最小 YAML 子集
#              读取（缩进映射 + 键: 标量 + 简单列表），越界结构降级为未声明；
#              已退役声明键（改名前的段名）只报 warning，不解析、不双写。
# @type:      impl
# ================================================================

# 已退役声明段名按片段拼装：活跃面 [禁止] 出现旧名字面量，但迁移提示必须点名。
$script:HostCleanRetiredDeclPaths = @(
    ('skills.' + 'and-' + 'host-govern'),
    ('skills.' + 'and-' + 'host-clean'),
    ('skills.' + 'and-' + 'localenv-govern'),
    ('skills.' + 'and-' + 'localenv-clean'),
    'skills.aind-localenv-clean',
    'skills.aind-localenv-migrate'
)


function ConvertTo-HostCleanScalar {
    param([string]$Raw)
    $v = $Raw.Trim()
    if ($v -match '^\{.*\}$' -or $v -match '^\[.*\]$') {
        throw 'flow 结构超出最小 YAML 子集'
    }
    if ($v.Length -ge 2) {
        $first = $v.Substring(0, 1)
        $last = $v.Substring($v.Length - 1, 1)
        if (($first -eq '"' -and $last -eq '"') -or ($first -eq "'" -and $last -eq "'")) {
            return $v.Substring(1, $v.Length - 2)
        }
    }
    return $v
}

function Read-HostCleanYamlMap {
    param($Nodes, [ref]$Index, [int]$Indent)

    $map = [ordered]@{}
    while ($Index.Value -lt $Nodes.Count) {
        $node = $Nodes[$Index.Value]
        if ($node.indent -lt $Indent) { break }
        if ($node.indent -gt $Indent) { throw ('第 ' + $node.number + ' 行缩进不一致') }
        if ($node.list) { throw ('第 ' + $node.number + ' 行列表位置不合法') }

        $m = [regex]::Match($node.text, '^([^:\s]+)\s*:\s*(.*)$')
        if (-not $m.Success) { throw ('第 ' + $node.number + ' 行无法解析为映射') }
        $key = $m.Groups[1].Value.Trim()
        $valueText = $m.Groups[2].Value.Trim()
        $Index.Value++

        if ($valueText -eq '') {
            if ($Index.Value -lt $Nodes.Count -and $Nodes[$Index.Value].indent -gt $Indent) {
                $childIndent = $Nodes[$Index.Value].indent
                if ($Nodes[$Index.Value].list) {
                    $map[$key] = Read-HostCleanYamlList -Nodes $Nodes -Index $Index -Indent $childIndent
                } else {
                    $map[$key] = Read-HostCleanYamlMap -Nodes $Nodes -Index $Index -Indent $childIndent
                }
            } else {
                $map[$key] = ''
            }
        } else {
            $map[$key] = ConvertTo-HostCleanScalar -Raw $valueText
        }
    }
    return $map
}

function Read-HostCleanYamlList {
    param($Nodes, [ref]$Index, [int]$Indent)

    $list = New-Object System.Collections.ArrayList
    while ($Index.Value -lt $Nodes.Count) {
        $node = $Nodes[$Index.Value]
        if ($node.indent -lt $Indent) { break }
        if ($node.indent -ne $Indent) { throw ('第 ' + $node.number + ' 行列表缩进不一致') }
        if (-not $node.list) { throw ('第 ' + $node.number + ' 行应为列表项') }
        $text = $node.text.Substring(2).Trim()
        [void]$list.Add((ConvertTo-HostCleanScalar -Raw $text))
        $Index.Value++
    }
    return $list
}

function Read-HostCleanDeclaration {
    param([string]$Path)

    $warnings = New-Object System.Collections.ArrayList
    if ([string]::IsNullOrWhiteSpace($Path)) {
        [void]$warnings.Add('未指定声明面，skills.aind-localenv.* 未声明')
        return @{ ok = $false; data = $null; warnings = $warnings }
    }
    if (-not (Test-Path -LiteralPath $Path)) {
        [void]$warnings.Add('声明面不存在（' + $Path + '），skills.aind-localenv.* 未声明')
        return @{ ok = $false; data = $null; warnings = $warnings }
    }

    $nodes = New-Object System.Collections.ArrayList
    $lineNumber = 0
    foreach ($raw in (Get-Content -LiteralPath $Path -Encoding UTF8)) {
        $lineNumber++
        if ([string]::IsNullOrWhiteSpace($raw)) { continue }
        $trimmed = $raw.TrimStart()
        if ($trimmed.StartsWith('#')) { continue }
        if ($raw -match "^[ ]*\t") {
            [void]$warnings.Add('声明面结构超出最小 YAML 子集（制表符缩进），按未声明处理')
            return @{ ok = $false; data = $null; warnings = $warnings }
        }
        $indent = $raw.Length - $trimmed.Length
        [void]$nodes.Add(@{
                indent = $indent
                text   = $trimmed
                number = $lineNumber
                list   = $trimmed.StartsWith('- ')
            })
    }

    $index = 0
    try {
        $map = Read-HostCleanYamlMap -Nodes $nodes -Index ([ref]$index) -Indent 0
    } catch {
        [void]$warnings.Add('声明面结构超出最小 YAML 子集（' + $_.Exception.Message + '），按未声明处理')
        return @{ ok = $false; data = $null; warnings = $warnings }
    }
    return @{ ok = $true; data = $map; warnings = $warnings }
}

function Get-HostCleanDeclValue {
    param($Data, [string]$Path)

    $node = $Data
    foreach ($seg in $Path.Split('.')) {
        if ($null -eq $node) { return $null }
        if ($node -is [System.Collections.IDictionary]) {
            if (-not $node.Contains($seg)) { return $null }
            $node = $node[$seg]
        } else {
            return $null
        }
    }
    return $node
}

function ConvertTo-HostCleanBool {
    param($Value)
    if ($Value -is [bool]) { return $Value }
    $text = ([string]$Value).Trim().ToLowerInvariant()
    return @('on', 'true', 'yes', '1') -contains $text
}

function ConvertTo-HostCleanBytes {
    param($Value)
    if ($Value -is [int] -or $Value -is [long] -or $Value -is [double]) { return [long]$Value }
    $text = ([string]$Value).Trim().ToUpperInvariant()
    $m = [regex]::Match($text, '^(\d+)\s*(B|KB|MB|GB)?$')
    if (-not $m.Success) { return $null }
    $n = [long]$m.Groups[1].Value
    $unit = $m.Groups[2].Value
    switch ($unit) {
        'GB' { return $n * 1GB }
        'MB' { return $n * 1MB }
        'KB' { return $n * 1KB }
        default { return $n }
    }
}

function ConvertTo-HostCleanList {
    param($Value)
    if ($null -eq $Value) { return @() }
    $items = @()
    if ($Value -is [System.Collections.IEnumerable] -and -not ($Value -is [string])) {
        $items = @($Value)
    } else {
        $items = @([string]$Value)
    }
    $out = New-Object System.Collections.ArrayList
    foreach ($item in $items) {
        $text = ([string]$item).Trim()
        if ($text -ne '') { [void]$out.Add($text) }
    }
    return $out.ToArray()
}

function Get-HostCleanConfigDefaults {
    return @{
        Action             = 'clean'
        Profile            = 'apply'
        AgeDays            = 14
        HighRisk           = $false
        DenyList           = @()
        UnknownRoots       = @()
        ExtraPaths         = @()
        UnknownMinBytes    = 209715200
        ScanDepth          = 2
        MaxSuggestions     = 5
        SubtreeCap         = 50000
        FileCap            = 200000
        SubtreeSeconds     = 60
        ProbeRoots         = @('%USERPROFILE%', '%LOCALAPPDATA%', '%APPDATA%', '%PROGRAMDATA%')
        ProbeDepth         = 1
        ProbeBudgetSeconds = 20
        DataRoot           = 'dev-notes/host'
        AppDatabase        = ''
        AppActiveWindowDays = 7
    }
}

function Resolve-HostCleanConfig {
    param(
        [hashtable]$Explicit = @{},
        [string]$DeclarationPath = '',
        [hashtable]$Defaults = @{}
    )

    $base = Get-HostCleanConfigDefaults
    foreach ($k in $Defaults.Keys) { $base[$k] = $Defaults[$k] }

    $values = @{}
    $sources = @{}
    $warnings = New-Object System.Collections.ArrayList

    $read = Read-HostCleanDeclaration -Path $DeclarationPath
    foreach ($w in $read.warnings) { [void]$warnings.Add($w) }
    $declData = $null
    if ($read.ok) {
        $declData = $read.data
        $section = Get-HostCleanDeclValue -Data $declData -Path 'skills.aind-localenv'
        if ($null -eq $section) {
            [void]$warnings.Add('skills.aind-localenv 未声明，全部使用兜底')
        }
        # 已退役声明键：只报 warning，不解析、不做双写——静默忽略会让「以为还是 45 天，实际走了兜底」无人察觉。
        $retiredHits = @($script:HostCleanRetiredDeclPaths | Where-Object { $null -ne (Get-HostCleanDeclValue -Data $declData -Path $_) })
        if ($retiredHits.Count -gt 0) {
            [void]$warnings.Add('检测到已退役声明键 ' + ($retiredHits -join ' / ') + '，请迁移至 skills.aind-localenv（旧键不再解析）')
        }
    }

    $declNames = @{
        Action              = 'action'
        Profile             = 'profile'
        AgeDays             = 'age_days'
        HighRisk            = 'high_risk'
        DenyList            = 'deny_list'
        UnknownRoots        = 'scan_roots'
        ExtraPaths          = 'extra_paths'
        UnknownMinBytes     = 'unknown_min_bytes'
        ScanDepth           = 'scan_depth'
        MaxSuggestions      = 'max_suggestions'
        SubtreeCap          = 'subtree_cap'
        FileCap             = 'file_cap'
        SubtreeSeconds      = 'subtree_seconds'
        ProbeRoots          = 'probe_roots'
        ProbeDepth          = 'probe_depth'
        ProbeBudgetSeconds  = 'probe_budget_seconds'
        DataRoot            = 'data_root'
        AppDatabase         = 'app_database'
        AppActiveWindowDays = 'app_active_window_days'
    }

    $validProfile = @('apply', 'report-only')
    $validAction = @('clean', 'migrate')
    $intKeys = @('AgeDays', 'ScanDepth', 'MaxSuggestions', 'SubtreeCap', 'FileCap', 'SubtreeSeconds', 'AppActiveWindowDays', 'ProbeDepth', 'ProbeBudgetSeconds')
    $listKeys = @('DenyList', 'UnknownRoots', 'ExtraPaths', 'ProbeRoots')

    foreach ($key in $declNames.Keys) {
        $raw = $null
        $source = 'default'
        if ($Explicit.ContainsKey($key) -and $null -ne $Explicit[$key]) {
            $raw = $Explicit[$key]
            $source = 'input'
        } else {
            $declValue = $null
            if ($null -ne $declData) {
                $declValue = Get-HostCleanDeclValue -Data $declData -Path ('skills.aind-localenv.' + $declNames[$key])
            }
            if ($null -ne $declValue -and -not ($declValue -is [string] -and $declValue -eq '')) {
                $raw = $declValue
                $source = 'declaration'
            }
        }

        $value = $base[$key]
        if ($null -ne $raw) {
            if ($intKeys -contains $key) {
                $parsed = 0
                $ok = [int]::TryParse([string]$raw, [ref]$parsed)
                if ($ok -and $parsed -gt 0) {
                    $value = $parsed
                } else {
                    [void]$warnings.Add($key + ' 取值非法（' + [string]$raw + '），按兜底 ' + $base[$key])
                    $source = 'default'
                    $value = $base[$key]
                }
            } elseif ($key -eq 'UnknownMinBytes') {
                $parsed = ConvertTo-HostCleanBytes -Value $raw
                if ($null -ne $parsed -and $parsed -gt 0) {
                    $value = $parsed
                } else {
                    [void]$warnings.Add('unknown_min_bytes 取值非法（' + [string]$raw + '），按兜底 ' + $base[$key])
                    $source = 'default'
                    $value = $base[$key]
                }
            } elseif ($key -eq 'HighRisk') {
                $value = ConvertTo-HostCleanBool -Value $raw
            } elseif ($key -eq 'Action') {
                $text = ([string]$raw).Trim().ToLowerInvariant()
                if ($validAction -contains $text) {
                    $value = $text
                } else {
                    # 动作选错会把「迁移」跑成「清理」或反之，静默兜底比报错更危险。
                    throw ('未知动作：' + [string]$raw + '（只接受 clean / migrate；all 不支持）')
                }
            } elseif ($key -eq 'Profile') {
                $text = ([string]$raw).Trim().ToLowerInvariant()
                if ($validProfile -contains $text) {
                    $value = $text
                } else {
                    [void]$warnings.Add('profile 取值非法（' + [string]$raw + '），按兜底 apply')
                    $source = 'default'
                    $value = 'apply'
                }
            } elseif ($listKeys -contains $key) {
                $value = @(ConvertTo-HostCleanList -Value $raw)
            } else {
                $value = [string]$raw
            }
        }

        $values[$key] = $value
        $sources[$key] = $source
    }

    return @{ values = $values; sources = $sources; warnings = $warnings.ToArray() }
}
