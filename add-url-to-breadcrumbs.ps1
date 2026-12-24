$ErrorActionPreference = 'Stop'

$servicesDir = Join-Path $PSScriptRoot 'services'

$slugs = @(
    'wiring',
    'electrical-panels',
    'lighting',
    'sockets-switches',
    'equipment-connection',
    'power-supply',
    'repair-modernization',
    'complete-electrical-installation',
    'warehouse-electrical',
    'commercial-electrical',
    'house-electrical'
)

foreach ($slug in $slugs) {
    $file = Join-Path $servicesDir "$slug\index.html"
    if (-not (Test-Path $file)) {
        Write-Host "SKIP: $file not found" -ForegroundColor Yellow
        continue
    }

    $content = Get-Content $file -Raw -Encoding UTF8

    if ($content -notmatch '"BreadcrumbList"') {
        Write-Host "SKIP: $slug - no BreadcrumbList" -ForegroundColor Yellow
        continue
    }

    # Заменяем "item": "URL" } на "item": "URL", "url": "URL" } внутри BreadcrumbList
    $pattern = '("item"\s*:\s*"([^"]+)")'
    $newContent = [regex]::Replace($content, $pattern, '$1, "url": "$2"')

    if ($newContent -eq $content) {
        Write-Host "SKIP: $slug - no changes" -ForegroundColor Yellow
        continue
    }

    $utf8Bom = New-Object System.Text.UTF8Encoding($true)
    [System.IO.File]::WriteAllText($file, $newContent, $utf8Bom)
    Write-Host "OK: $slug - url added" -ForegroundColor Green
}

Write-Host "`nDone. Check git diff." -ForegroundColor Cyan