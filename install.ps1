<#
.SYNOPSIS
    Installs Pewo Types plugin for IDA Pro by creating a symbolic link.

.DESCRIPTION
    This script creates a symbolic link from IDA's plugins directory to the
    pewo_types_loader.py file. Supports being run from a linked location.

.PARAMETER Uninstall
    Remove the plugin link instead of installing.

.EXAMPLE
    .\install.ps1
    .\install.ps1 -Uninstall
#>

param(
    [switch]$Uninstall
)

# Resolve the actual script location (follows symlinks)
$scriptPath = $MyInvocation.MyCommand.Path
if ($scriptPath) {
    $scriptFile = Get-Item $scriptPath
    # Follow symlink if this script is linked
    while ($scriptFile.LinkType -eq 'SymbolicLink') {
        $scriptFile = Get-Item $scriptFile.Target
    }
    $pluginRoot = $scriptFile.DirectoryName
} else {
    $pluginRoot = $PSScriptRoot
}

$loaderFile = Join-Path $pluginRoot "pewo_types_loader.py"
$linkName = "pewo_types_loader.py"

# Find IDA plugins directory
$idaPluginsPaths = @(
    "$env:APPDATA\Hex-Rays\IDA Pro\plugins",
    "$env:USERPROFILE\.idapro\plugins"
)

$idaPluginsDir = $null
foreach ($path in $idaPluginsPaths) {
    if (Test-Path $path) {
        $idaPluginsDir = $path
        break
    }
}

# Create plugins dir if IDA Pro folder exists but plugins doesn't
if (-not $idaPluginsDir) {
    $idaProDir = "$env:APPDATA\Hex-Rays\IDA Pro"
    if (Test-Path $idaProDir) {
        $idaPluginsDir = Join-Path $idaProDir "plugins"
        New-Item -ItemType Directory -Path $idaPluginsDir -Force | Out-Null
        Write-Host "Created plugins directory: $idaPluginsDir" -ForegroundColor Yellow
    } else {
        Write-Host "Error: Could not find IDA Pro directory." -ForegroundColor Red
        Write-Host "Searched:" -ForegroundColor Red
        $idaPluginsPaths | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
        exit 1
    }
}

$linkPath = Join-Path $idaPluginsDir $linkName

if ($Uninstall) {
    # Uninstall
    if (Test-Path $linkPath) {
        Remove-Item $linkPath -Force
        Write-Host "Uninstalled: Removed $linkPath" -ForegroundColor Green
    } else {
        Write-Host "Plugin not installed at $linkPath" -ForegroundColor Yellow
    }
} else {
    # Install
    if (-not (Test-Path $loaderFile)) {
        Write-Host "Error: Loader file not found: $loaderFile" -ForegroundColor Red
        exit 1
    }

    # Update the PLUGIN_PATH in loader to point to actual location
    $loaderContent = Get-Content $loaderFile -Raw
    $updatedContent = $loaderContent -replace 'PLUGIN_PATH = Path\(r"[^"]*"\)', "PLUGIN_PATH = Path(r`"$pluginRoot`")"
    Set-Content $loaderFile -Value $updatedContent -NoNewline

    # Remove existing link/file if present
    if (Test-Path $linkPath) {
        Remove-Item $linkPath -Force
        Write-Host "Removed existing: $linkPath" -ForegroundColor Yellow
    }

    # Create symbolic link (requires admin or developer mode)
    try {
        New-Item -ItemType SymbolicLink -Path $linkPath -Target $loaderFile -ErrorAction Stop | Out-Null
        Write-Host "Installed successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "  Plugin root: $pluginRoot" -ForegroundColor Cyan
        Write-Host "  Link created: $linkPath" -ForegroundColor Cyan
        Write-Host "  -> $loaderFile" -ForegroundColor DarkCyan
        Write-Host ""
        Write-Host "Restart IDA Pro to load the plugin." -ForegroundColor Yellow
        Write-Host "Hotkey: Ctrl+Shift+J" -ForegroundColor Yellow
    } catch {
        Write-Host "Error: Failed to create symbolic link." -ForegroundColor Red
        Write-Host "Try running PowerShell as Administrator, or enable Developer Mode." -ForegroundColor Red
        Write-Host ""
        Write-Host "Alternative: Copy the file manually:" -ForegroundColor Yellow
        Write-Host "  Copy-Item `"$loaderFile`" `"$linkPath`"" -ForegroundColor White
        exit 1
    }
}
