# ================================================================
# @component: and-localenv-govern/tests/_testlib
# @desc:      测试公共库——断言计数、fixture 目录、mtime 控制、汇总退出。
#              仅被 *.test.ps1 点源加载，不参与运行时。
# @type:      test
# ================================================================

$script:TestPass = 0
$script:TestFail = 0
$script:TestFailures = New-Object System.Collections.ArrayList

function Write-TestResult {
    param([string]$Name, [bool]$Ok, [string]$Detail = '')
    if ($Ok) {
        $script:TestPass++
        Write-Host ("  PASS  " + $Name)
    } else {
        $script:TestFail++
        [void]$script:TestFailures.Add($Name + $(if ($Detail) { "  [" + $Detail + "]" } else { '' }))
        Write-Host ("  FAIL  " + $Name + $(if ($Detail) { "  [" + $Detail + "]" } else { '' }))
    }
}

function Assert-True {
    param($Condition, [string]$Name)
    Write-TestResult -Name $Name -Ok ([bool]$Condition)
}

function Assert-False {
    param($Condition, [string]$Name)
    Write-TestResult -Name $Name -Ok (-not [bool]$Condition)
}

function Assert-Equal {
    param($Expected, $Actual, [string]$Name)
    $ok = $false
    if ($null -eq $Expected -and $null -eq $Actual) {
        $ok = $true
    } elseif ($null -ne $Expected -and $null -ne $Actual) {
        $ok = [string]$Expected -eq [string]$Actual
    }
    $detail = "期望=" + [string]$Expected + " 实际=" + [string]$Actual
    Write-TestResult -Name $Name -Ok $ok -Detail $(if ($ok) { '' } else { $detail })
}

function Assert-Match {
    param([string]$Text, [string]$Pattern, [string]$Name)
    $ok = $false
    if ($null -ne $Text) { $ok = $Text -match $Pattern }
    Write-TestResult -Name $Name -Ok $ok -Detail $(if ($ok) { '' } else { "未匹配 " + $Pattern })
}

function Assert-FileExists {
    param([string]$Path, [string]$Name)
    Write-TestResult -Name $Name -Ok (Test-Path -LiteralPath $Path) -Detail $Path
}

function New-TestRoot {
    param([string]$Name)
    $path = Join-Path $env:TEMP ("and-localenv-govern-" + $Name + "-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
    [void](New-Item -ItemType Directory -Path $path -Force)
    return (Get-Item -LiteralPath $path -Force).FullName
}

function New-TestFile {
    param([string]$Path, [string]$Content = 'x', [datetime]$LastWrite)
    $parent = Split-Path -Parent $Path
    if ($parent -and -not (Test-Path -LiteralPath $parent)) {
        [void](New-Item -ItemType Directory -Path $parent -Force)
    }
    [IO.File]::WriteAllText($Path, $Content)
    if ($PSBoundParameters.ContainsKey('LastWrite')) {
        [IO.File]::SetLastWriteTime($Path, $LastWrite)
    }
    return $Path
}

function Set-TestTreeMtime {
    param([string]$Path, [datetime]$LastWrite)
    if (-not (Test-Path -LiteralPath $Path)) { return }
    $item = Get-Item -LiteralPath $Path -Force
    if (-not $item.PSIsContainer) {
        [IO.File]::SetLastWriteTime($Path, $LastWrite)
        return
    }
    Get-ChildItem -LiteralPath $Path -Recurse -Force | ForEach-Object {
        if (-not $_.PSIsContainer) { [IO.File]::SetLastWriteTime($_.FullName, $LastWrite) }
    }
    [IO.Directory]::SetLastWriteTime($Path, $LastWrite)
}

function Complete-Tests {
    param([string]$Suite)
    Write-Host ''
    Write-Host ("[" + $Suite + "] 通过 " + $script:TestPass + " / 失败 " + $script:TestFail)
    if ($script:TestFail -gt 0) {
        foreach ($f in $script:TestFailures) { Write-Host ("  - " + $f) }
        exit 1
    }
    exit 0
}
