# Script to check for connected Android devices
# This helps find your device name for the .env file

Write-Host "Checking for Android devices..." -ForegroundColor Cyan
Write-Host ""

# Common ADB locations
$adbPaths = @(
    "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe",
    "$env:ANDROID_HOME\platform-tools\adb.exe",
    "C:\Android\Sdk\platform-tools\adb.exe"
)

$adbFound = $null
foreach ($path in $adbPaths) {
    if (Test-Path $path) {
        $adbFound = $path
        Write-Host "Found ADB at: $path" -ForegroundColor Green
        break
    }
}

if (-not $adbFound) {
    Write-Host "ADB not found in common locations." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please:" -ForegroundColor Yellow
    Write-Host "1. Install Android Studio from https://developer.android.com/studio"
    Write-Host "2. Install Android SDK Platform-Tools via SDK Manager"
    Write-Host "3. Or provide the full path to adb.exe"
    Write-Host ""
    Write-Host "Alternative: Use Android Emulator"
    Write-Host "  - Open Android Studio"
    Write-Host "  - Tools → Device Manager"
    Write-Host "  - Create and start an emulator"
    exit
}

Write-Host ""
Write-Host "Checking connected devices..." -ForegroundColor Cyan
Write-Host ""

$devices = & $adbFound devices
Write-Host $devices

$deviceLines = $devices | Where-Object { $_ -match "device$" }
if ($deviceLines.Count -eq 0) {
    Write-Host ""
    Write-Host "No devices found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Make sure:" -ForegroundColor Yellow
    Write-Host "1. USB Debugging is enabled on your device"
    Write-Host "2. Device is connected via USB"
    Write-Host "3. You've accepted the USB debugging prompt on your device"
    Write-Host ""
    Write-Host "Or start an Android Emulator from Android Studio"
} else {
    Write-Host ""
    Write-Host "Device(s) found!" -ForegroundColor Green
    Write-Host ""
    
    foreach ($line in $deviceLines) {
        $deviceId = ($line -split '\s+')[0]
        Write-Host "Device ID: $deviceId" -ForegroundColor Cyan
        Write-Host "Getting device information..." -ForegroundColor Yellow
        
        # Get Android version
        $androidVersion = & $adbFound -s $deviceId shell getprop ro.build.version.release 2>$null
        $androidVersion = $androidVersion.Trim()
        
        # Get Android SDK version
        $sdkVersion = & $adbFound -s $deviceId shell getprop ro.build.version.sdk 2>$null
        $sdkVersion = $sdkVersion.Trim()
        
        # Get device model
        $deviceModel = & $adbFound -s $deviceId shell getprop ro.product.model 2>$null
        $deviceModel = $deviceModel.Trim()
        
        # Get device manufacturer
        $manufacturer = & $adbFound -s $deviceId shell getprop ro.product.manufacturer 2>$null
        $manufacturer = $manufacturer.Trim()
        
        Write-Host "  Platform Name: Android" -ForegroundColor White
        Write-Host "  Platform Version: $androidVersion" -ForegroundColor White
        Write-Host "  SDK Version: $sdkVersion" -ForegroundColor White
        Write-Host "  Automation Name: UiAutomator2" -ForegroundColor White
        Write-Host "  Device Model: $manufacturer $deviceModel" -ForegroundColor White
        Write-Host ""
        Write-Host "Use these values in API requests:" -ForegroundColor Green
        Write-Host "  device_name: $deviceId" -ForegroundColor Cyan
        Write-Host "  platform_name: Android" -ForegroundColor Cyan
        Write-Host "  platform_version: $androidVersion" -ForegroundColor Cyan
        Write-Host "  automation_name: UiAutomator2" -ForegroundColor Cyan
        Write-Host ""
    }
}

