$ErrorActionPreference = 'Stop'

$serviceMap = @{
    'wiring'                           = '\u041c\u043e\u043d\u0442\u0430\u0436 \u044d\u043b\u0435\u043a\u0442\u0440\u043e\u043f\u0440\u043e\u0432\u043e\u0434\u043a\u0438 \u0438 \u043a\u0430\u0431\u0435\u043b\u044c\u043d\u044b\u0445 \u043b\u0438\u043d\u0438\u0439'
    'electrical-panels'                = '\u042d\u043b\u0435\u043a\u0442\u0440\u043e\u0449\u0438\u0442\u044b'
    'lighting'                         = '\u041e\u0441\u0432\u0435\u0449\u0435\u043d\u0438\u0435'
    'sockets-switches'                 = '\u0420\u043e\u0437\u0435\u0442\u043a\u0438 \u0438 \u0432\u044b\u043a\u043b\u044e\u0447\u0430\u0442\u0435\u043b\u0438'
    'equipment-connection'             = '\u041f\u043e\u0434\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435 \u043e\u0431\u043e\u0440\u0443\u0434\u043e\u0432\u0430\u043d\u0438\u044f'
    'power-supply'                     = '\u042d\u043b\u0435\u043a\u0442\u0440\u043e\u0441\u043d\u0430\u0431\u0436\u0435\u043d\u0438\u0435'
    'repair-modernization'             = '\u0420\u0435\u043c\u043e\u043d\u0442 \u0438 \u043c\u043e\u0434\u0435\u0440\u043d\u0438\u0437\u0430\u0446\u0438\u044f'
    'complete-electrical-installation' = '\u041a\u043e\u043c\u043f\u043b\u0435\u043a\u0441\u043d\u044b\u0439 \u044d\u043b\u0435\u043a\u0442\u0440\u043e\u043c\u043e\u043d\u0442\u0430\u0436'
    'warehouse-electrical'             = '\u0421\u043a\u043b\u0430\u0434'
    'commercial-electrical'            = '\u041a\u043e\u043c\u043c\u0435\u0440\u0447\u0435\u0441\u043a\u0438\u0439 \u043e\u0431\u044a\u0435\u043a\u0442'
    'house-electrical'                 = '\u0427\u0430\u0441\u0442\u043d\u044b\u0439 \u0434\u043e\u043c'
}

$servicesDir = Join-Path $PSScriptRoot 'services'

foreach ($slug in $serviceMap.Keys) {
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

    # Находим начало JSON-LD
    $jsonStart = $content.IndexOf('<script type="application/ld+json">')
    if ($jsonStart -lt 0) {
        Write-Host "ERROR: JSON-LD start not found in $slug" -ForegroundColor Red
        continue
    }

    # Находим первый </script> после начала JSON-LD
    $jsonEnd = $content.IndexOf('</script>', $jsonStart)
    if ($jsonEnd -lt 0) {
        Write-Host "ERROR: JSON-LD end not found in $slug" -ForegroundColor Red
        continue
    }

    # Ищем последнюю ] перед </script> (внутри JSON-LD)
    $bracketPos = $content.LastIndexOf(']', $jsonEnd)
    if ($bracketPos -lt $jsonStart) {
        Write-Host "ERROR: ] not found inside JSON-LD in $slug" -ForegroundColor Red
        continue
    }

    $name = $serviceMap[$slug]
    $url = "https://volt71.ru/services/$slug/"

    $breadcrumb = @"
,
    {
      "@type": "BreadcrumbList",
      "@id": "$url#breadcrumb",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "\u0413\u043b\u0430\u0432\u043d\u0430\u044f", "item": "https://volt71.ru/" },
        { "@type": "ListItem", "position": 2, "name": "\u0423\u0441\u043b\u0443\u0433\u0438", "item": "https://volt71.ru/#services" },
        { "@type": "ListItem", "position": 3, "name": "$name", "item": "$url" }
      ]
    }
"@

    $before = $content.Substring(0, $bracketPos).TrimEnd()
    $after = $content.Substring($bracketPos)

    $newContent = $before + $breadcrumb + "`n  " + $after

    $utf8Bom = New-Object System.Text.UTF8Encoding($true)
    [System.IO.File]::WriteAllText($file, $newContent, $utf8Bom)

    Write-Host "OK: $slug" -ForegroundColor Green
}

Write-Host "`nDone. Check git diff." -ForegroundColor Cyan