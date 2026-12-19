# Universal installer for Skill Agent (Windows PowerShell)
# Usage: .\install.ps1 [target_dir] [additional setup_skill.py flags...]
# Example: .\install.ps1 . --adapters all --install-git-hook

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SetupScript = Join-Path $ScriptDir "scripts\setup_skill.py"

$ForwardArgs = @()
for ($i = 0; $i -lt $args.Count; $i++) {
    $tok = [string]$args[$i]
    switch ($tok) {
        "-Target" {
            if ($i + 1 -lt $args.Count) {
                $ForwardArgs += [string]$args[++$i]
            }
        }
        "-CleanOld" {
            if ($i + 1 -lt $args.Count) {
                $ForwardArgs += @("--clean-old", [string]$args[++$i])
            }
        }
        "-Adapters" {
            if ($i + 1 -lt $args.Count) {
                $ForwardArgs += @("--adapters", [string]$args[++$i])
            }
        }
        "-NoGlobal" { $ForwardArgs += "--no-global" }
        "-GlobalOnly" { $ForwardArgs += "--global-only" }
        "-NoMemory" { $ForwardArgs += "--no-memory" }
        "-NoOverwrite" { $ForwardArgs += "--no-overwrite" }
        "-InstallGitHook" { $ForwardArgs += "--install-git-hook" }
        default { $ForwardArgs += $tok }
    }
}

python $SetupScript @ForwardArgs
