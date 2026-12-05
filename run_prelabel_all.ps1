# Pre-label 6 clip con lai (clip07 da xong). Chay trong thu muc repo:
#   powershell -ExecutionPolicy Bypass -File .\run_prelabel_all.ps1
$env:PYTHONUTF8 = "1"
$clips = @("clip05_N4","clip01_C01","clip02_C07","clip03_C03","clip04_N2","clip06_N6")
foreach ($c in $clips) {
    $out = ".\cvat_export\team_${c}_prelabel.xml"
    if (Test-Path $out) { Write-Host "Bo qua $c (da co $out)"; continue }
    Write-Host "=== $c bat dau $(Get-Date -Format HH:mm:ss) ==="
    python scripts/prelabel_video.py ".\frames\$c" --output $out `
        --run-report ".\cvat_export\prelabel_run_${c}.json" `
        --labels-config .\configs\labels_v0.json `
        --sam2-batch 15
    if ($LASTEXITCODE -ne 0) { Write-Host "LOI o $c - dung lai"; exit 1 }
    Write-Host "=== $c xong $(Get-Date -Format HH:mm:ss) ==="
}
Write-Host "XONG CA 6 CLIP"
