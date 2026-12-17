# AI PC Control v1 - one-command installer
# Usage (PowerShell, inside the extracted folder):
#   powershell -ExecutionPolicy Bypass -File .\install.ps1
# It asks yes/no approvals one by one. ANY "no" stops everything:
# nothing is installed, no autostart is created, no permission is granted.
# No auto-update ever. Nothing connects to anyone except the AI you
# connect yourself (MCP) or an API key you put on your own device.

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Here

function Ask-Yes($Question) {
    while ($true) {
        $a = Read-Host "$Question [yes/no]"
        if ($a -match '^(?i)yes|y$') { return $true }
        if ($a -match '^(?i)no|n$')  { return $false }
        Write-Host "Please type yes or no."
    }
}

Write-Host "=== AI PC Control v1 installer ==="
Write-Host "Answer every question. One 'no' = stop, nothing happens."
Write-Host ""

$questions = @(
    "1) This is YOUR device and you allow an AI you connect to see your screen?",
    "2) You allow that AI to move the mouse and type on the keyboard (live)?",
    "3) You understand: if YOU move the mouse, control pauses and asks to continue?",
    "4) You understand: government / bank / payment sites are refused always, no override?",
    "5) You understand: personal/delete/send/subscribe actions ask you first, refusal stops them?",
    "6) You understand: sensitive areas are blurred before the AI sees them, and trying to bypass the blur is forbidden?",
    "7) You understand: NO auto-update ever; updates only by you, only from the official GitHub repo?",
    "8) Install Python packages from requirements.txt (pyautogui, Pillow) now?",
    "9) Start automatically (live) every time you log in to Windows?",
    "10) Final: install and enable AI PC Control v1 on this device?"
)

foreach ($q in $questions) {
    if (-not (Ask-Yes $q)) {
        Write-Host ""
        Write-Host "You answered no. Stopped. Nothing was installed or enabled."
        Write-Host "The AI cannot use this device until you run this again and answer yes to all."
        exit 1
    }
}

# Python check
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "Python not found. Install Python from python.org, then run this again."
    exit 1
}

Write-Host "Installing packages..."
python -m pip install -r "$Here\requirements.txt"
if ($LASTEXITCODE -ne 0) { Write-Host "pip failed. Stopped."; exit 1 }

# Autostart (live) at logon: a .bat in the Startup folder.
# It only runs the local MCP server with AI_PC_LIVE=1. It does not
# update itself and does not connect to anyone on its own; an AI you
# connect (MCP config / your own API key on this device) is the only link.
$startup = [Environment]::GetFolderPath('Startup')
$bat = Join-Path $startup "ai-pc-control.bat"
$lines = @(
    "@echo off",
    "cd /d `"$Here`"",
    "set AI_PC_LIVE=1",
    "python `"$Here\mcp_server.py`""
)
Set-Content -Path $bat -Value $lines -Encoding ASCII
Write-Host "Autostart created: $bat"

Write-Host ""
Write-Host "Done. AI PC Control v1 is installed and will start live at logon."
Write-Host "To connect your AI: copy the message in MESSAGE-FOR-AI.md and send it to your AI,"
Write-Host "or add this MCP server in its settings:"
Write-Host "  command: python"
Write-Host "  args:    $Here\mcp_server.py"
Write-Host "  env:     AI_PC_LIVE=1"
Write-Host "Starting it now for this session (close this window to stop it)..."
$env:AI_PC_LIVE = "1"
python "$Here\mcp_server.py"
