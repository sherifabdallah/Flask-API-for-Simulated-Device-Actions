# Script to start Appium server with Android SDK environment variables set

Write-Host "Starting Appium server with Android SDK configuration..." -ForegroundColor Cyan
Write-Host ""

# Set Android SDK environment variables
$env:ANDROID_HOME = "C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk"
$env:ANDROID_SDK_ROOT = "C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk"

# Add platform-tools to PATH for this session
$env:PATH = "$env:ANDROID_HOME\platform-tools;$env:PATH"

Write-Host "Environment variables set:" -ForegroundColor Green
Write-Host "  ANDROID_HOME: $env:ANDROID_HOME"
Write-Host "  ANDROID_SDK_ROOT: $env:ANDROID_SDK_ROOT"
Write-Host ""

# Verify ADB is accessible
if (Test-Path "$env:ANDROID_HOME\platform-tools\adb.exe") {
    Write-Host "ADB found at: $env:ANDROID_HOME\platform-tools\adb.exe" -ForegroundColor Green
} else {
    Write-Host "Warning: ADB not found at expected location" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Starting Appium server..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

# Start Appium with environment variables
appium

