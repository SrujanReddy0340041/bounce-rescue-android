# 100% LOCAL Windows Android Build Script for Bounce Rescue
# Builds BOTH a Play Store release .aab AND a testable debug .apk right on your PC!
$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$srcDir = Join-Path $root "pygbag_src"
$androidDir = Join-Path $root "android_app"
$webAssetsDir = Join-Path $androidDir "app\src\main\assets\web"
$distDir = Join-Path $root "dist"

Write-Host "=== 1. Syncing latest game source ===" -ForegroundColor Cyan
if (Test-Path (Join-Path $root "..\bounce_rescue.py")) {
    Copy-Item (Join-Path $root "..\bounce_rescue.py") (Join-Path $root "bounce_rescue.py") -Force
    Copy-Item (Join-Path $root "..\bounce_rescue_levels.py") (Join-Path $root "bounce_rescue_levels.py") -Force
}

New-Item -ItemType Directory -Path $srcDir -Force | Out-Null
Copy-Item (Join-Path $root "main.py") (Join-Path $srcDir "main.py") -Force
Copy-Item (Join-Path $root "bounce_rescue.py") (Join-Path $srcDir "bounce_rescue.py") -Force
Copy-Item (Join-Path $root "bounce_rescue_levels.py") (Join-Path $srcDir "bounce_rescue_levels.py") -Force
if (Test-Path (Join-Path $root "assets\icon_512.png")) {
    Copy-Item (Join-Path $root "assets\icon_512.png") (Join-Path $srcDir "favicon.png") -Force
}

Write-Host "=== 2. Packaging Pygame bundle with Pygbag ===" -ForegroundColor Cyan
python -m pygbag --build --ume_block 0 --title "Bounce Rescue" --icon (Join-Path $srcDir "favicon.png") $srcDir

if (Test-Path $webAssetsDir) { Remove-Item $webAssetsDir -Recurse -Force }
New-Item -ItemType Directory -Path $webAssetsDir -Force | Out-Null
Copy-Item (Join-Path $srcDir "build\web\*") $webAssetsDir -Recurse -Force

# Copy 512x512 launcher icon into mipmap-xxxhdpi
$iconDir = Join-Path $androidDir "app\src\main\res\mipmap-xxxhdpi"
New-Item -ItemType Directory -Path $iconDir -Force | Out-Null
Copy-Item (Join-Path $root "assets\icon_512.png") (Join-Path $iconDir "ic_launcher.png") -Force

Write-Host "=== 3. Compiling Android .aab & .apk locally with Gradle ===" -ForegroundColor Cyan
$gradle = Get-ChildItem "$env:USERPROFILE\.gradle\wrapper\dists" -Recurse -Filter "gradle.bat" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $gradle) { $gradle = (Get-Command gradle -ErrorAction SilentlyContinue).Source }
if (-not $gradle) { throw "Gradle not found! Install Gradle or open android_app in Android Studio once." }

Push-Location $androidDir
try {
    & $gradle bundleRelease assembleDebug --no-daemon
} finally {
    Pop-Location
}

New-Item -ItemType Directory -Path $distDir -Force | Out-Null
$aab = Join-Path $androidDir "app\build\outputs\bundle\release\app-release.aab"
$apk = Join-Path $androidDir "app\build\outputs\apk\debug\app-debug.apk"
if (Test-Path $aab) {
    Copy-Item $aab (Join-Path $distDir "bounce-rescue-release.aab") -Force
    Write-Host "SUCCESS! Release AAB: $(Join-Path $distDir 'bounce-rescue-release.aab')" -ForegroundColor Green
}
if (Test-Path $apk) {
    Copy-Item $apk (Join-Path $distDir "bounce-rescue-debug.apk") -Force
    Write-Host "SUCCESS! Debug APK:   $(Join-Path $distDir 'bounce-rescue-debug.apk')" -ForegroundColor Green
}
