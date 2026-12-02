param([string]$HostAddress)
$ErrorActionPreference = 'Stop'
if (-not $HostAddress) {
    $HostAddress = Get-NetIPAddress -InterfaceAlias Tailscale -AddressFamily IPv4 -AddressState Preferred |
        Select-Object -First 1 -ExpandProperty IPAddress
}
[Net.IPAddress]$parsed = [Net.IPAddress]::None
if (-not [Net.IPAddress]::TryParse($HostAddress, [ref]$parsed) -or
    $parsed.AddressFamily -ne [Net.Sockets.AddressFamily]::InterNetwork) {
    throw 'Connect Tailscale first or pass a valid IPv4 address using -HostAddress.'
}
$addressBytes = $parsed.GetAddressBytes()
if ($addressBytes[0] -ne 100 -or $addressBytes[1] -lt 64 -or $addressBytes[1] -gt 127) {
    throw 'Choose the IPv4 address shown for this PC in Tailscale.'
}
if (Get-NetTCPConnection -LocalPort 10041 -State Listen -ErrorAction SilentlyContinue) {
    throw 'A local server is already running. Use the launcher to stop it before starting this source copy.'
}
Push-Location $PSScriptRoot
try {
    python -u "$PSScriptRoot/servidor.py" $parsed.ToString()
    if ($LASTEXITCODE -ne 0) { throw "Server exited with code $LASTEXITCODE." }
} finally {
    Pop-Location
}
