# ================================================================
# @component: and-localenv-govern/scripts/lib/platform
# @desc:      平台判定与提权判定——平台只用于选择适配器与 catalog 域，
#              不改变机制语义；提权判定只读。
# @type:      impl
# ================================================================

function Get-HostCleanPlatform {
    if ($env:OS -eq 'Windows_NT') { return 'windows' }
    if ($IsLinux) { return 'linux' }
    if ($IsMacOS) { return 'darwin' }
    $p = [System.Environment]::OSVersion.Platform
    return ([string]$p).ToLowerInvariant()
}

function Test-HostCleanElevated {
    try {
        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $principal = New-Object Security.Principal.WindowsPrincipal($identity)
        return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch {
        return $false
    }
}
