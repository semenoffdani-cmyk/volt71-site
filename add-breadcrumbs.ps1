$serviceMap = Get-Content (Join-Path $PSScriptRoot 'names.json') -Raw -Encoding UTF8 | ConvertFrom-Json

$servicesDir = Join-Path $PSScriptRoot 'services'

foreach ($prop in $serviceMap.PSObject.Properties) {
    $slug = $prop.Name
    $name = $prop.Value
    $file = Join-Path $servicesDir "$slug\index.html"

    if (-not (Test-Path $file)) {
        Write-Host "SKIP: $file not found" -ForegroundColor Yellow
        continue
    }

    $content = Get-Content $file -Raw -Encoding UTF8

    if ($content -match '"BreadcrumbList"') {
        Write-Host "SKIP: $slug - already has BreadcrumbList" -ForegroundColor Yellow
        continue
    }

    $url = "https://volt71.ru/services/$slug/"

    $breadcrumb = @"
    {
      "@type": "BreadcrumbList",
      "@id": "$url#breadcrumb",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Главная", "item": "https://volt71.ru/" },
        { "@type": "ListItem", "position": 2, "name": "Услуги", "item": "https://volt71.ru/#services" },
        { "@type": "ListItem", "position": 3, "name": "$name", "item": "$url" }
      ]
    },
"@

    $jsonEndPattern = '(?s)(\s*\]\s*\}\s*</script>)'
    $matches = [regex]::Matches($content, $jsonEndPattern)

    if ($matches.Count -eq 0) {
        Write-Host "ERROR: @graph end not found in $slug" -ForegroundColor Red
        continue
    }

    $lastMatch = $matches[$matches.Count - 1]
    $insertPos = $lastMatch.Index

    $newContent = $content.Substring(0, $insertPos) + "`n," + $breadcrumb + $content.Substring($insertPos)

    Set-Content -Path $file -Value $newContent -Encoding UTF8 -NoNewline
    Write-Host "OK: $slug - BreadcrumbList added" -ForegroundColor Green
}

Write-Host "`nDone. Check git diff." -ForegroundColor Cyan