<#
.SYNOPSIS
Menjalankan server UMKM Lab (FastAPI + React UI di http://127.0.0.1:8000).
Jalankan dari folder root umkm-rag:  .\interface\start.ps1
Tambahkan -SkipDocker jika Qdrant & Ollama sudah berjalan atau ingin memakai mode demo.
#>
param(
    [switch]$SkipDocker
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if (-not $SkipDocker) {
    Write-Host "Menyalakan Qdrant & Ollama via Docker Compose..." -ForegroundColor Cyan
    docker compose up -d qdrant ollama
}

if (-not (Test-Path "interface\frontend\dist\index.html")) {
    Write-Host "Build frontend belum ditemukan. Menjalankan npm run build..." -ForegroundColor Yellow
    Push-Location interface\frontend
    npm run build
    Pop-Location
}

Write-Host "`nMembuka UMKM Lab di http://127.0.0.1:8000 ..." -ForegroundColor Green
Write-Host "Tekan Ctrl+C untuk berhenti.`n"
Set-Location interface\backend
..\..\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
