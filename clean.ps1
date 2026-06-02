param(
    [string]$Root = (Get-Location).Path,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

Write-Host "Scanning: $Root"

$targetFolders = Get-ChildItem -LiteralPath $Root -Directory -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object {
        $_.Name -eq "__pycache__" -or
        $_.Name -eq ".git"
    }

$targetFiles = Get-ChildItem -LiteralPath $Root -File -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object {
        $_.Name -eq ".env"
    }

foreach ($file in $targetFiles) {
    if ($DryRun) {
        Write-Host "[DRY RUN] Would delete file: $($file.FullName)"
    }
    else {
        Remove-Item -LiteralPath $file.FullName -Force
        Write-Host "Deleted file: $($file.FullName)"
    }
}

foreach ($folder in $targetFolders) {
    if ($DryRun) {
        Write-Host "[DRY RUN] Would delete folder: $($folder.FullName)"
    }
    else {
        Remove-Item -LiteralPath $folder.FullName -Recurse -Force
        Write-Host "Deleted folder: $($folder.FullName)"
    }
}

Write-Host "Done."