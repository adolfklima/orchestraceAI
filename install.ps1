#Requires -Version 5.1
<#
.SYNOPSIS
    Installs orchestrace-AI into your project.

.DESCRIPTION
    Downloads and installs the Claude Code orchestration framework
    (15 skills, 10 agents, 9 commands, security hooks) into the target project.

.PARAMETER Path
    Target project directory. Default: current directory.

.PARAMETER Minimal
    Skip Python dependency installation.

.PARAMETER Symlink
    Create symlink to shared orchestrace instead of copying files.
    Updates automatically when orchestrace repo is updated.

.EXAMPLE
    # Quick install into current project
    irm https://raw.githubusercontent.com/adolfklima/orchestraceAI/main/install.ps1 | iex

.EXAMPLE
    # Install into specific project
    .\install.ps1 -Path "C:\Users\me\my-project"

.EXAMPLE
    # Symlink mode (shared orchestrace, always up to date)
    .\install.ps1 -Symlink
#>

param(
    [string]$Path = (Get-Location).Path,
    [switch]$Minimal,
    [switch]$Symlink
)

$ErrorActionPreference = "Stop"
$REPO_URL = "https://github.com/adolfklima/orchestraceAI.git"
$REPO_ZIP = "https://github.com/adolfklima/orchestraceAI/archive/refs/heads/main.zip"

# --- Colors ---
function Write-OK { param($msg) Write-Host "  [OK] " -ForegroundColor Green -NoNewline; Write-Host $msg }
function Write-Warn { param($msg) Write-Host "  [!]  " -ForegroundColor Yellow -NoNewline; Write-Host $msg }
function Write-Fail { param($msg) Write-Host "  [X]  " -ForegroundColor Red -NoNewline; Write-Host $msg }
function Write-Step { param($msg) Write-Host "`n  >> " -ForegroundColor Cyan -NoNewline; Write-Host $msg }

# --- Banner ---
Write-Host ""
Write-Host "  ╔══════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "  ║  orchestrace-AI Installer                    ║" -ForegroundColor Cyan
Write-Host "  ║  15 skills | 10 agents | 9 commands | hooks  ║" -ForegroundColor Cyan
Write-Host "  ╚══════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# --- Check target ---
$TargetPath = Resolve-Path -Path $Path -ErrorAction SilentlyContinue
if (-not $TargetPath) {
    Write-Fail "Target directory not found: $Path"
    exit 1
}
$TargetPath = $TargetPath.Path
Write-Step "Target: $TargetPath"

# --- Check if already installed ---
if (Test-Path (Join-Path $TargetPath ".claude")) {
    $response = Read-Host "  .claude/ already exists. Overwrite? (y/N)"
    if ($response -ne "y" -and $response -ne "Y") {
        Write-Host "  Cancelled."
        exit 0
    }
}

# --- Prerequisites ---
Write-Step "Checking prerequisites..."

$hasGit = Get-Command git -ErrorAction SilentlyContinue
$hasPython = Get-Command python -ErrorAction SilentlyContinue
$hasClaude = Get-Command claude -ErrorAction SilentlyContinue

if ($hasGit) { Write-OK "git" } else { Write-Warn "git not found (needed for hooks)" }
if ($hasPython) { Write-OK "python" } else { Write-Warn "python not found (needed for formatters)" }
if ($hasClaude) { Write-OK "claude" } else { Write-Warn "claude not found — install: npm install -g @anthropic-ai/claude-code" }

# --- Download ---
Write-Step "Downloading orchestrace-AI..."

$TempDir = Join-Path ([System.IO.Path]::GetTempPath()) "orchestrace-ai-$(Get-Random)"

if ($hasGit) {
    git clone --depth 1 --quiet $REPO_URL $TempDir 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Fail "Git clone failed. Trying ZIP download..."
        $hasGit = $null
    }
}

if (-not $hasGit) {
    $ZipPath = Join-Path ([System.IO.Path]::GetTempPath()) "orchestrace-ai.zip"
    try {
        Invoke-WebRequest -Uri $REPO_ZIP -OutFile $ZipPath -UseBasicParsing
        Expand-Archive -Path $ZipPath -DestinationPath $TempDir -Force
        # ZIP extracts into a subdirectory
        $SubDir = Get-ChildItem $TempDir -Directory | Select-Object -First 1
        $TempDir = $SubDir.FullName
        Remove-Item $ZipPath -Force
    } catch {
        Write-Fail "Download failed: $_"
        exit 1
    }
}

Write-OK "Downloaded to temp"

# --- Install ---
Write-Step "Installing..."

$ItemsToCopy = @(
    @{ Src = ".claude"; Type = "dir" }
    @{ Src = "CLAUDE.md"; Type = "file" }
    @{ Src = "docs"; Type = "dir" }
    @{ Src = "tiers"; Type = "dir" }
)

if ($Symlink) {
    # --- Symlink mode ---
    # Keep a local copy of the repo for symlinking
    $SharedDir = Join-Path $env:USERPROFILE ".claude\orchestrace-ai"
    if (Test-Path $SharedDir) { Remove-Item $SharedDir -Recurse -Force }
    Move-Item $TempDir $SharedDir

    # Create symlinks
    foreach ($item in $ItemsToCopy) {
        $src = Join-Path $SharedDir $item.Src
        $dst = Join-Path $TargetPath $item.Src

        if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }

        if ($item.Src -eq "CLAUDE.md") {
            # CLAUDE.md is always copied (project-specific)
            Copy-Item $src $dst
            Write-OK "Copied $($item.Src) (project-specific)"
        } else {
            New-Item -ItemType SymbolicLink -Path $dst -Target $src -Force | Out-Null
            Write-OK "Symlinked $($item.Src) -> $src"
        }
    }
    Write-Host ""
    Write-Warn "Symlink mode: update orchestrace with 'cd $SharedDir && git pull'"
} else {
    # --- Copy mode ---
    foreach ($item in $ItemsToCopy) {
        $src = Join-Path $TempDir $item.Src
        $dst = Join-Path $TargetPath $item.Src

        if (-not (Test-Path $src)) {
            Write-Warn "Not found: $($item.Src) (skipped)"
            continue
        }

        if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }

        if ($item.Type -eq "dir") {
            Copy-Item $src $dst -Recurse
        } else {
            Copy-Item $src $dst
        }
        Write-OK "Installed $($item.Src)"
    }

    # Cleanup temp
    Remove-Item $TempDir -Recurse -Force -ErrorAction SilentlyContinue
}

# --- Create directories for hooks ---
$markersDir = Join-Path $env:USERPROFILE ".claude\markers"
$logsDir = Join-Path $env:USERPROFILE ".claude\logs"
if (-not (Test-Path $markersDir)) { New-Item -ItemType Directory -Path $markersDir -Force | Out-Null }
if (-not (Test-Path $logsDir)) { New-Item -ItemType Directory -Path $logsDir -Force | Out-Null }

# --- Python dependencies ---
if (-not $Minimal -and $hasPython) {
    Write-Step "Installing Python tools..."
    $deps = @("black", "isort", "pytest", "pytest-cov", "pytest-asyncio")
    try {
        python -m pip install --quiet $deps 2>$null
        Write-OK "Installed: $($deps -join ', ')"
    } catch {
        Write-Warn "pip install failed — install manually: pip install $($deps -join ' ')"
    }
}

# --- Done ---
Write-Host ""
Write-Host "  ╔══════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "  ║  Installation complete!                      ║" -ForegroundColor Green
Write-Host "  ╚══════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "  Next steps:" -ForegroundColor White
Write-Host "    1. cd $TargetPath"
Write-Host "    2. claude"
Write-Host ""
Write-Host "  Available commands:" -ForegroundColor White
Write-Host "    /plan      — Plan a feature"
Write-Host "    /review    — Code review"
Write-Host "    /scan      — Security scan (RAPTOR)"
Write-Host "    /deploy    — Deploy"
Write-Host "    @architect — System design"
Write-Host "    @coder     — Implementation"
Write-Host ""
Write-Host "  Edit CLAUDE.md to customize for your project." -ForegroundColor Yellow
Write-Host ""
