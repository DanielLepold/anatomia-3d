# Kis webszerver Windowsra, telepites nelkul. Csak errol a geprol erheto el. Az inditas.bat hivja.
param([int]$Port = 8123, [switch]$NeNyisd)
$gyoker = [IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
$tipus = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript; charset=utf-8'; '.css'='text/css; charset=utf-8'; '.json'='application/json; charset=utf-8'; '.webmanifest'='application/manifest+json'; '.png'='image/png'; '.jpg'='image/jpeg'; '.glb'='model/gltf-binary' }
$szerver = $null
foreach ($p in $Port..($Port + 9)) {
  $h = New-Object System.Net.HttpListener
  $h.Prefixes.Add("http://localhost:$p/")
  try { $h.Start(); $szerver = $h; break } catch { $h.Close() }
}
if (-not $szerver) { Write-Host 'Nem talaltam szabad portot.'; exit 1 }
$cim = "http://localhost:$p/"
Write-Host "Fut: $cim"
Write-Host 'Leallitas: zard be ezt az ablakot.'
if (-not $NeNyisd) { Start-Process $cim }
while ($szerver.IsListening) {
  $k = $szerver.GetContext(); $v = $k.Response
  try {
    $ut = [Uri]::UnescapeDataString($k.Request.Url.AbsolutePath).TrimStart('/')
    if ($ut -eq '') { $ut = 'index.html' }
    $f = [IO.Path]::GetFullPath([IO.Path]::Combine($gyoker, $ut))
    if ($f.StartsWith($gyoker) -and [IO.File]::Exists($f)) {
      $b = [IO.File]::ReadAllBytes($f)
      $t = $tipus[[IO.Path]::GetExtension($f).ToLower()]
      if (-not $t) { $t = 'application/octet-stream' }
      $v.ContentType = $t; $v.ContentLength64 = $b.Length
      if ($k.Request.HttpMethod -ne 'HEAD') { $v.OutputStream.Write($b, 0, $b.Length) }
    } else { $v.StatusCode = 404 }
  } catch { } finally { try { $v.Close() } catch { } }
}
