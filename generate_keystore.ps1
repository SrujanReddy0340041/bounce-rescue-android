# Generates your private Google Play Release Keystore using OpenJDK 17 keytool
# IMPORTANT: Keep the generated keystore file and passwords backed up safely!
# Losing this keystore prevents you from publishing updates to the same app.

$keytool = (Get-Command keytool -ErrorAction SilentlyContinue).Source
if (-not $keytool) {
    Write-Error "keytool not found! Make sure OpenJDK 17 is on your PATH."
    exit 1
}

$outFile = Join-Path $PSScriptRoot "bounce_rescue_release.keystore"
if (Test-Path $outFile) {
    Write-Host "Keystore already exists at: $outFile" -ForegroundColor Yellow
    exit 0
}

Write-Host "Creating Google Play release keystore at: $outFile" -ForegroundColor Cyan
Write-Host "You will be prompted to enter a strong password and your name/org details." -ForegroundColor Gray
& $keytool -genkeypair -v -storetype PKCS12 -keystore $outFile -alias bouncerescue -keyalg RSA -keysize 2048 -validity 10000

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Keystore created successfully! Back it up safely outside your project folder." -ForegroundColor Green
    Write-Host "To sign an unsigned .aab locally:"
    Write-Host '  jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 -keystore bounce_rescue_release.keystore bin\bouncerescue-1.0.0-arm64-v8a_armeabi-v7a-release-unsigned.aab bouncerescue'
}
