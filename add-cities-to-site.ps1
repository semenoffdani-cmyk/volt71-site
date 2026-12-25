$ErrorActionPreference = 'Stop'

$root = $PSScriptRoot
$servicesDir = Join-Path $root 'services'
$rootIndex = Join-Path $root 'index.html'

$chekino = '"\u0429\u0451\u043a\u0438\u043d\u043e"'
$sovetsk = '"\u0421\u043e\u0432\u0435\u0442\u0441\u043a"'

$cityAddition = @"
,
        { "@type": "City", "name": $chekino },
        { "@type": "City", "name": $sovetsk }
"@

$files = @($rootIndex)
foreach ($slug in @('wiring','electrical-panels','lighting','sockets-switches','equipment-connection','power-supply','repair-modernization','complete-electrical-installation','warehouse-electrical','commercial-electrical','house-electrical')) {
    $f = Join-Path $servicesDir "$slug\index.html"
    if (Test-Path $f) { $files += $f }
}

foreach ($file in $files) {
    $content = Get-Content $file -Raw -Encoding UTF8

    if ($content -match '\\u0429\\u0451\\u043a\\u0438\\u043d\\u043e') {
        Write-Host "SKIP areaServed: $file - cities already exist" -ForegroundColor Yellow
        continue
    }

    $pattern = '(?s)("areaServed"\s*:\s*\[)(.*?)(\])'
    $matches = [regex]::Matches($content, $pattern)
    if ($matches.Count -eq 0) {
        Write-Host "ERROR: areaServed not found in $file" -ForegroundColor Red
        continue
    }

    $newContent = [regex]::Replace($content, $pattern, {
        param($m)
        $inner = $m.Groups[2].Value.TrimEnd()
        if ($inner.EndsWith(',')) { $inner = $inner.Substring(0, $inner.Length - 1) }
        return $m.Groups[1].Value + $inner + $cityAddition + "`n      " + $m.Groups[3].Value
    })

    $utf8Bom = New-Object System.Text.UTF8Encoding($true)
    [System.IO.File]::WriteAllText($file, $newContent, $utf8Bom)
    Write-Host "OK areaServed: $file" -ForegroundColor Green
}

Write-Host "`nDone. Check git diff." -ForegroundColor Cyan