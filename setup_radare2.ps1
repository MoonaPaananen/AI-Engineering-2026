# Download the latest radare2 Windows build into ./tools
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path tools | Out-Null

$release = Invoke-RestMethod "https://api.github.com/repos/radareorg/radare2/releases/latest"
$asset = $release.assets | Where-Object { $_.name -like "*w64.zip" } | Select-Object -First 1
if (-not $asset) { throw "Windows build not found in the latest release." }

Write-Host "Downloading $($asset.name)..."
Invoke-WebRequest $asset.browser_download_url -OutFile "tools/radare2.zip"
Expand-Archive "tools/radare2.zip" -DestinationPath "tools" -Force
Remove-Item "tools/radare2.zip"

Write-Host "radare2 installed to ./tools"

