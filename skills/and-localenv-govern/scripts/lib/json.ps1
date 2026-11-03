# ================================================================
# @component: and-localenv-govern/scripts/lib/json
# @desc:      确定性 JSON 序列化——不依赖 ConvertTo-Json（PS 5.1 对哈希表 /
#              集合存在发散与爆炸问题）；只输出 JSON 基本类型，支持
#              [ordered] / Hashtable / 数组 / 标量 / 一般对象属性；带深度上限
#              防环。运行时与测试共用。
# @type:      impl
# ================================================================

function ConvertTo-HostCleanJsonText {
    param([string]$Text)

    if ($null -eq $Text) { $Text = '' }
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append('"')
    for ($i = 0; $i -lt $Text.Length; $i++) {
        $c = $Text[$i]
        $code = [int]$c
        if ($c -eq '\') { [void]$sb.Append('\\') }
        elseif ($c -eq '"') { [void]$sb.Append('\"') }
        elseif ($code -eq 10) { [void]$sb.Append('\n') }
        elseif ($code -eq 13) { [void]$sb.Append('\r') }
        elseif ($code -eq 9) { [void]$sb.Append('\t') }
        elseif ($code -lt 32) { [void]$sb.Append('\u' + $code.ToString('x4')) }
        else { [void]$sb.Append($c) }
    }
    [void]$sb.Append('"')
    return $sb.ToString()
}

function Write-HostCleanJsonNode {
    param(
        $Node,
        [System.Text.StringBuilder]$Sb,
        [int]$Level = 0,
        [int]$MaxDepth = 32
    )

    if ($Level -gt $MaxDepth) { [void]$Sb.Append('null'); return }

    if ($null -eq $Node) { [void]$Sb.Append('null'); return }

    if ($Node -is [bool]) {
        if ($Node) { [void]$Sb.Append('true') } else { [void]$Sb.Append('false') }
        return
    }
    if ($Node -is [string]) {
        [void]$Sb.Append((ConvertTo-HostCleanJsonText -Text $Node))
        return
    }
    if ($Node -is [char]) {
        [void]$Sb.Append((ConvertTo-HostCleanJsonText -Text ([string]$Node)))
        return
    }
    if ($Node -is [datetime]) {
        [void]$Sb.Append((ConvertTo-HostCleanJsonText -Text $Node.ToString('o')))
        return
    }
    if ($Node -is [System.ValueType]) {
        $text = [System.Convert]::ToString($Node, [System.Globalization.CultureInfo]::InvariantCulture)
        [void]$Sb.Append($text)
        return
    }

    if ($Node -is [System.Collections.IDictionary]) {
        $keys = @($Node.Keys)
        if (-not ($Node -is [System.Collections.Specialized.OrderedDictionary])) {
            $keys = @($keys | Sort-Object { [string]$_ })
        }
        [void]$Sb.Append('{')
        $first = $true
        foreach ($k in $keys) {
            if (-not $first) { [void]$Sb.Append(',') }
            $first = $false
            [void]$Sb.Append((ConvertTo-HostCleanJsonText -Text ([string]$k)))
            [void]$Sb.Append(':')
            Write-HostCleanJsonNode -Node $Node[$k] -Sb $Sb -Level ($Level + 1) -MaxDepth $MaxDepth
        }
        [void]$Sb.Append('}')
        return
    }

    if ($Node -is [System.Collections.IEnumerable]) {
        [void]$Sb.Append('[')
        $first = $true
        foreach ($item in $Node) {
            if (-not $first) { [void]$Sb.Append(',') }
            $first = $false
            Write-HostCleanJsonNode -Node $item -Sb $Sb -Level ($Level + 1) -MaxDepth $MaxDepth
        }
        [void]$Sb.Append(']')
        return
    }

    [void]$Sb.Append('{')
    $first = $true
    foreach ($p in $Node.PSObject.Properties) {
        if (-not $first) { [void]$Sb.Append(',') }
        $first = $false
        [void]$Sb.Append((ConvertTo-HostCleanJsonText -Text ([string]$p.Name)))
        [void]$Sb.Append(':')
        Write-HostCleanJsonNode -Node $p.Value -Sb $Sb -Level ($Level + 1) -MaxDepth $MaxDepth
    }
    [void]$Sb.Append('}')
}

function ConvertTo-HostCleanJson {
    param($InputObject, [int]$MaxDepth = 32)

    $sb = New-Object System.Text.StringBuilder
    Write-HostCleanJsonNode -Node $InputObject -Sb $sb -Level 0 -MaxDepth $MaxDepth
    return $sb.ToString()
}
