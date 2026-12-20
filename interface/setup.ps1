<#
.SYNOPSIS
Setup satu kali untuk environment eksperimen B0-B6 & A1-A7 (Backend FastAPI + Frontend React).
Jalankan dari folder root umkm-rag:  .\interface\setup.ps1
#>
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "[1/5] Sinkronisasi Python environment (.venv)..." -ForegroundColor Cyan
uv sync --locked

Write-Host "[2/5] Install dependensi backend FastAPI..." -ForegroundColor Cyan
uv pip install --python .venv\Scripts\python.exe -r interface\backend\requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[3/5] File .env dibuat dari .env.example." -ForegroundColor Green
} else {
    Write-Host "[3/5] File .env sudah ada, dilewati." -ForegroundColor Yellow
}

Write-Host "[4/5] Install & build frontend React..." -ForegroundColor Cyan
Push-Location interface\frontend
npm install --no-audit --no-fund
npm run build
Pop-Location

Write-Host "[5/5] Cek status layanan (Qdrant & Ollama)..." -ForegroundColor Cyan
.venv\Scripts\python.exe -m src.rag doctor

Write-Host "`nSetup selesai!" -ForegroundColor Green
Write-Host "Langkah berikutnya:"
Write-Host "  1. Pastikan Docker Desktop aktif, lalu jalankan:"
Write-Host "     docker compose up -d qdrant ollama"
Write-Host "     docker compose exec ollama ollama pull qwen2.5:1.5b"
Write-Host "  2. Jika index Qdrant belum dibangun: .venv\Scripts\python.exe -m src.rag build --rebuild"
Write-Host "  3. Jalankan aplikasi: .\interface\start.ps1"
