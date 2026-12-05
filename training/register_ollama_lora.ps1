<#
.SYNOPSIS
Mendaftarkan model hasil QLoRA Google Colab (GGUF) ke container Docker Ollama lokal
dan mengaktifkan UMKM_LORA_MODEL di file .env untuk Konfigurasi B5 & Ablation A4.

Cara pakai (dari folder root umkm-rag):
  1. Simpan file hasil download dari Colab/Google Drive ke folder `training\artifacts\`:
     - training\artifacts\qwen2.5-1.5b-umkm-lora-q8_0.gguf
     - (opsional) training\artifacts\umkm_b5_evidence.zip
  2. Jalankan:
     .\training\register_ollama_lora.ps1
#>
param(
    [string]$ModelName = "qwen2.5-umkm-lora:1.5b",
    [string]$GgufPath = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$ArtifactsDir = Join-Path $PSScriptRoot "artifacts"
New-Item -ItemType Directory -Force -Path $ArtifactsDir | Out-Null

$ZipFile = Join-Path $ArtifactsDir "umkm_b5_evidence.zip"
if (Test-Path $ZipFile) {
    Write-Host "[1/5] Mengekstrak bukti training (umkm_b5_evidence.zip)..." -ForegroundColor Cyan
    Expand-Archive -Path $ZipFile -DestinationPath $ArtifactsDir -Force
}

if (-not $GgufPath) {
    $Found = Get-ChildItem -Path $ArtifactsDir -Filter "*.gguf" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $Found) {
        throw "File .gguf belum ditemukan di $ArtifactsDir. Unduh 'qwen2.5-1.5b-umkm-lora-q8_0.gguf' dari Google Drive ke folder training\artifacts\ terlebih dahulu."
    }
    $GgufPath = $Found.FullName
}
$GgufLeaf = Split-Path -Leaf $GgufPath
Write-Host "[2/5] Menggunakan file GGUF: $GgufLeaf" -ForegroundColor Green

$ModelfileOut = Join-Path $ArtifactsDir "Modelfile"
$Template = Get-Content (Join-Path $PSScriptRoot "Modelfile.template") -Raw
$ModelfileContent = $Template -replace "FROM \./qwen2\.5-1\.5b-umkm-lora-q8_0\.gguf", "FROM ./$GgufLeaf"
Set-Content -Path $ModelfileOut -Value $ModelfileContent -Encoding UTF8

Write-Host "[3/5] Memastikan container Ollama berjalan & menyalin GGUF..." -ForegroundColor Cyan
docker compose up -d ollama
docker compose exec ollama mkdir -p /tmp/umkm_lora
docker compose cp "$GgufPath" "ollama:/tmp/umkm_lora/$GgufLeaf"
docker compose cp "$ModelfileOut" "ollama:/tmp/umkm_lora/Modelfile"

Write-Host "[4/5] Membuat model Ollama '$ModelName'..." -ForegroundColor Cyan
docker compose exec ollama ollama create $ModelName -f /tmp/umkm_lora/Modelfile
docker compose exec ollama rm -rf /tmp/umkm_lora

$EnvFile = Join-Path $Root ".env"
if (-not (Test-Path $EnvFile)) {
    Copy-Item (Join-Path $Root ".env.example") $EnvFile
}
$EnvContent = Get-Content $EnvFile -Raw
if ($EnvContent -match "(?m)^UMKM_LORA_MODEL=.*$") {
    $EnvContent = [regex]::Replace($EnvContent, "(?m)^UMKM_LORA_MODEL=.*$", "UMKM_LORA_MODEL=$ModelName")
} else {
    $EnvContent = $EnvContent.TrimEnd() + "`r`nUMKM_LORA_MODEL=$ModelName`r`n"
}
Set-Content -Path $EnvFile -Value $EnvContent -Encoding UTF8

Write-Host "[5/5] Verifikasi daftar model di Ollama & update .env selesai!" -ForegroundColor Green
docker compose exec ollama ollama list
Write-Host "`nUMKM_LORA_MODEL=$ModelName sudah diaktifkan di .env." -ForegroundColor Green
Write-Host "Restart server UI (.\interface\start.ps1 -SkipDocker), lalu B5 dan A4-on siap dijalankan!"
