# Launch the Linux backend through an existing WSL2 distribution. No automatic installation or elevation.
param([string]$Distro = '', [int]$Port = 8765)
$ErrorActionPreference = 'Stop'
if ($Port -lt 1024 -or $Port -gt 65535) { throw 'Choose a port between 1024 and 65535.' }
if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) { throw 'WSL is missing. Read WINDOWS_SETUP.md.' }
$wslArgs = @()
if ($Distro) { $wslArgs += @('-d', $Distro) }
Write-Host 'Installed WSL distributions (choose one listed as version 2):'
& wsl.exe --list --verbose
if ($LASTEXITCODE -ne 0) { throw 'WSL is not ready. Read WINDOWS_SETUP.md.' }
# Convert the Windows project path without building a shell command string.
$linuxRoot = (& wsl.exe @wslArgs --exec wslpath -a -u $PSScriptRoot | Select-Object -Last 1).Trim()
if ($LASTEXITCODE -ne 0 -or -not $linuxRoot.StartsWith('/')) { throw 'Could not resolve the project path in WSL.' }
& wsl.exe @wslArgs --exec python3 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3 is missing in this distribution.' }
Write-Host "Open http://127.0.0.1:$Port/ in your Windows browser after the server starts."
Write-Host 'Use Settings > Connection check to verify your setup. Ctrl+C stops the server.'
& wsl.exe @wslArgs --exec python3 "$linuxRoot/app.py" --no-browser --port $Port
if ($LASTEXITCODE -ne 0) { throw 'CodeQuest did not start successfully. Check the server output.' }
