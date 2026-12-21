# SKILL-AGENT-NOW One-Line Global Installer for Windows (PowerShell)
$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Py = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } elseif (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { throw "Python 3.8+ not found. Install from https://python.org (check 'Add Python to PATH')." }

& $Py (Join-Path $RepoDir "scripts\install_universal.py") --global --doctor @args
