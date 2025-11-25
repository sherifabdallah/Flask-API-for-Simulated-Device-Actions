# Flask API for Simulated Device Actions

A Flask-based REST API that simulates slide and click actions on mobile devices using Appium. This API provides endpoints to interact with Android or iOS devices (real or emulated) through Appium automation.

## Quick Start

**Prerequisites:**
- Node.js installed (`node --version`)
- Appium Server installed (`npm install -g appium`)
- Android SDK installed (for Android) OR Xcode installed (for iOS, Mac only)
- ADB working (`adb devices` shows your device)
- Android Emulator running OR Physical device connected
- Appium server running (`appium` command)

## Architecture & Design Decisions

### Problem Analysis

When building this API, I considered several approaches:

**Approach 1: Monolithic Single-File Structure**
- Hard to test, difficult to maintain, no separation of concerns

**Approach 2: Direct Appium Calls in Routes**
- Tight coupling, makes testing difficult, mixes HTTP concerns with business logic

**Approach 3: Async Flask with Async Appium**
- Unnecessary complexity, Appium operations are inherently blocking

**Approach 4: Layered Architecture (Chosen)**
- Clean separation: Routes → Services → Drivers → Config
- Testable: Each layer can be tested independently
- Maintainable: Clear boundaries, easy to extend
- Scalable: Add new endpoints without touching existing code

### Project Structure

```
Projecx-Flask-API-for-Simulated-Device-Actions/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── routes/
│   │   └── device_routes.py     # API endpoints
│   ├── services/
│   │   └── appium_service.py    # Business logic
│   ├── drivers/
│   │   └── appium_driver.py     # WebDriver management
│   ├── config/
│   │   └── settings.py          # Configuration
│   └── models/
│       └── schemas.py           # Request validation
├── tests/
│   └── test_device_routes.py
├── requirements.txt
├── .env.example
└── app.py
```

## Requirements

- Python 3.11+
- Node.js 14+ (for Appium)
- Android SDK (Android) or Xcode (iOS, Mac only)
- Appium Server 2.0+

Python dependencies: Flask, Flask-CORS, Appium-Python-Client, python-dotenv, marshmallow

## Mobile Testing Environment Setup

### 1. Install Node.js

Download from https://nodejs.org/ (LTS version recommended)

**Linux:**
```bash
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt-get install -y nodejs
```

Verify: `node --version` and `npm --version`

### 2. Install Appium Server

```bash
npm install -g appium
npm install -g appium-doctor  # Optional but helpful
appium --version
```

### 3. Install Appium Drivers

```bash
appium driver install uiautomator2  # Android
appium driver install xcuitest        # iOS (Mac only)
appium driver list                    # Verify
```

### 4. Android Setup

#### Install Android Studio
1. Download from https://developer.android.com/studio
2. Install Android SDK, Platform-Tools, and Emulator
3. Create at least one Android Virtual Device (AVD)

#### Set Environment Variables

**Windows:**

Set ANDROID_HOME (required for Appium):
```powershell
[System.Environment]::SetEnvironmentVariable('ANDROID_HOME', 'C:\Users\YourUsername\AppData\Local\Android\Sdk', 'User')
[System.Environment]::SetEnvironmentVariable('ANDROID_SDK_ROOT', 'C:\Users\YourUsername\AppData\Local\Android\Sdk', 'User')
```

Or manually:
- System Properties → Environment Variables → New User Variable
- Variable name: `ANDROID_HOME`
- Variable value: `C:\Users\YourUsername\AppData\Local\Android\Sdk`
- Also add `ANDROID_SDK_ROOT` with the same value

Add to PATH:
- Edit PATH variable and add: `%ANDROID_HOME%\platform-tools`, `%ANDROID_HOME%\tools`, `%ANDROID_HOME%\tools\bin`

**Important:** After setting environment variables, restart your terminal/IDE and restart the Flask API for changes to take effect.

**Mac/Linux:**
Add to `~/.bashrc` or `~/.zshrc`:
```bash
export ANDROID_HOME=$HOME/Library/Android/sdk  # Mac
# OR export ANDROID_HOME=$HOME/Android/Sdk     # Linux
export PATH=$PATH:$ANDROID_HOME/platform-tools
export PATH=$PATH:$ANDROID_HOME/tools
export PATH=$PATH:$ANDROID_HOME/tools/bin
source ~/.bashrc  # Reload shell
```

#### Verify ADB
```bash
adb version
adb devices  # Should show "List of devices attached"
```

#### Create and Start Emulator
**Via Android Studio:** Tools → Device Manager → Create Device → Start

**Via Command Line:**
```bash
emulator -list-avds                    # List AVDs
emulator -avd YourAVDName            # Start emulator
adb devices                           # Verify connection
```

### 5. iOS Setup (Mac Only)

```bash
# Install Xcode from Mac App Store, then:
xcode-select --install                # Command line tools
xcrun simctl list devices             # List simulators
open -a Simulator                     # Start simulator
brew install carthage                 # Required for WebDriverAgent
```

### 6. Verify Appium Setup

```bash
# Terminal 1: Start Appium
appium

# Terminal 2: Verify
curl http://localhost:4723/status
appium-doctor  # Check setup
```

Test Appium Connection:
```bash
curl http://localhost:4723/status
```

If you see a JSON response, Appium is running correctly.

## Installing ADB (Android Debug Bridge)

If ADB is not found, you have several options:

### Option 1: Install Android Studio (Recommended)

This is the easiest way and includes everything you need:

1. Download Android Studio
   - Visit: https://developer.android.com/studio
   - Download and run the installer
   - During installation, make sure to install Android SDK, Platform-Tools, and Emulator

2. After Installation
   - ADB will be at: C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk\platform-tools\adb.exe
   - Add to PATH (optional but recommended): System Properties → Environment Variables → Add to PATH

3. Verify Installation
   ```powershell
   adb version
   ```

### Option 2: Install Only Platform-Tools (Lighter)

If you don't want full Android Studio:

1. Download Platform-Tools
   - Visit: https://developer.android.com/tools/releases/platform-tools
   - Download Windows ZIP
   - Extract to a folder (e.g., C:\platform-tools)

2. Add to PATH
   - System Properties → Environment Variables → Add to PATH: C:\platform-tools

3. Verify
   ```powershell
   adb version
   ```

### Option 3: Use Standalone ADB Installer

1. Download from: https://adb.clockworkmod.com/
2. Run installer
3. ADB will be added to PATH automatically

### After ADB Installation

Once ADB is installed, you can:

1. Check connected devices:
   ```powershell
   adb devices
   ```

2. Or use the helper script:
   ```powershell
   .\check_device.ps1
   ```

3. Update .env with your device name

4. Restart Flask API and test

## Project Setup

### 1. Clone Repository
```bash
git clone https://github.com/sherifabdallah/Projecx-Flask-API-for-Simulated-Device-Actions
cd Projecx-Flask-API-for-Simulated-Device-Actions
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate    # Linux/Mac
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```bash
# Flask Configuration
SECRET_KEY=your-secret-key-change-in-production
DEBUG=False

# Appium Server Configuration
APPIUM_SERVER_URL=http://localhost:4723

# Connection Settings
DRIVER_TIMEOUT=30
```

Required variables:
- APPIUM_SERVER_URL: Appium server address (default: http://localhost:4723)

Note: Device selection (device_name, platform_name, platform_version) is now done per-request in the API endpoints, not in the .env file. This allows you to work with multiple devices.

### 5. Start Appium Server

**Windows (PowerShell):**
```powershell
# Set environment variables and start Appium
$env:ANDROID_HOME = "C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk"
$env:ANDROID_SDK_ROOT = "C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk"
appium
```

Or use the helper script:
```powershell
.\start_appium.ps1
```

**Linux/Mac:**
```bash
export ANDROID_HOME=$HOME/Library/Android/sdk  # Mac
# OR export ANDROID_HOME=$HOME/Android/Sdk     # Linux
export ANDROID_SDK_ROOT=$ANDROID_HOME
appium
```

Keep the Appium terminal open while using the API.

### 6. Connect Device or Emulator

Option A: Use Android Emulator
1. Open Android Studio
2. Go to Tools → Device Manager
3. Click "Create Device" if you don't have one
4. Start an emulator (click the play button)
5. Note the device name (usually `emulator-5554`)

Option B: Use Physical Android Device
1. Enable USB Debugging on your device:
   - Settings → About Phone → Tap "Build Number" 7 times
   - Settings → Developer Options → Enable "USB Debugging"
2. Connect device via USB
3. Accept USB debugging prompt on device
4. Run `.\check_device.ps1` to find your device name
5. Or manually check: `adb devices` (if ADB is in PATH)

Get device information:
```powershell
.\check_device.ps1
```

This will show device_name, platform_version, and other details needed for API requests.

### 7. Run API
```bash
python app.py
```

API available at `http://localhost:5000`

Make sure Appium server is running before starting the API.

## Setting Up Real Device Connection

### Prerequisites

1. Android Device connected via USB
2. USB Debugging enabled on your device:
   - Go to Settings → About Phone
   - Tap "Build Number" 7 times to enable Developer Options
   - Go to Settings → Developer Options
   - Enable "USB Debugging"

### Steps to Connect Real Device

#### Step 1: Find ADB Path

ADB (Android Debug Bridge) comes with Android SDK. Common locations:
- Windows: `C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk\platform-tools\adb.exe`
- Or check Android Studio → SDK Manager → SDK Tools → Android SDK Platform-Tools

#### Step 2: Add ADB to PATH (Temporary)

```powershell
# Find your Android SDK path first
$env:ANDROID_HOME = "C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk"
$env:PATH += ";$env:ANDROID_HOME\platform-tools"

# Or use full path
& "C:\Users\Sherif Abdullah\AppData\Local\Android\Sdk\platform-tools\adb.exe" devices
```

#### Step 3: Check Connected Devices

```bash
adb devices
```

You should see something like:
```
List of devices attached
R58M12345678    device
```

Note the device ID (e.g., `R58M12345678`)

#### Step 4: Get Device Information

Run the helper script to get device details:
```powershell
.\check_device.ps1
```

This will show device_name, platform_version, and other details needed for API requests.

#### Step 5: Test API

Use the device information in your API requests. Device selection is done per-request, not in configuration.

## Quick Start: Testing with Real Device

### Current Status
- Appium Server: Installed and running
- Flask API: Installed and running
- Device: Need to connect device or emulator

### To See Real Device Interaction:

#### Option 1: Use Android Emulator (Recommended - Easiest)

1. Install Android Studio (if not already installed)
   - Download: https://developer.android.com/studio
   - Install Android SDK and Platform-Tools

2. Create and Start Emulator
   - Android Studio → Tools → Device Manager → Create Device → Start

3. Get Device Information
   - Run: .\check_device.ps1
   - This will show device_name, platform_version, and other details

4. Test Endpoints
   - Use the device information from step 3 in your API requests
   - Device selection is done per-request in the JSON body


#### Option 2: Use Physical Android Device

1. Enable USB Debugging
   - Settings → About Phone → Tap "Build Number" 7 times
   - Settings → Developer Options → Enable "USB Debugging"

2. Connect Device
   - Connect via USB cable
   - Accept "Allow USB Debugging" prompt on device

3. Find Device Information (Device Name, Platform Name, Platform Version, Automation Name)
   ```powershell
   .\check_device.ps1
   ```
   Or if ADB is in PATH:
   ```bash
   adb devices
   ```

4. Get Device Information (Device Name, Platform Name, Platform Version, Automation Name)
   ```powershell
   .\check_device.ps1
   ```
   This will show device_name, platform_version, and other details needed for API requests.

5. Test Endpoints
   - Use the device information from step 4 in your API requests
   - Device selection is done per-request in the JSON body

### What You'll See

When using a real device or emulator:
- Click: Will actually tap at coordinates on device screen
- Slide: Will actually swipe on device screen
- Health: Shows real device connection status

## API Endpoints

### Health Check
GET /api/health

Check API status. Optionally check device connection by providing device parameters as query string.

Request (API status only):
```bash
curl http://localhost:5000/api/health
```

Request (with device check):
```bash
curl "http://localhost:5000/api/health?device_name=emulator-5554&platform_name=Android&platform_version=16.0"
```

Response:
```json
{
  "status": "healthy",
  "api": "running",
  "device": {
    "connected": true,
    "device_name": "emulator-5554",
    "platform_name": "Android",
    "platform_version": "16.0"
  }
}
```

### Click Action
POST /api/click

Perform a click/tap action at specified coordinates on a specific device.

Request:
```bash
curl -X POST http://localhost:5000/api/click \
  -H "Content-Type: application/json" \
  -d '{
    "x": 500,
    "y": 400,
    "device_name": "emulator-5554",
    "platform_name": "Android",
    "platform_version": "16.0",
    "automation_name": "UiAutomator2"
}'
```

Required parameters:
- x, y: Click coordinates
- device_name: Device identifier (from `adb devices` or `.\check_device.ps1`)
- platform_name: "Android" or "iOS"
- platform_version: Platform version (e.g., "11.0", "12.0", "16.0")

Optional parameters:
- automation_name: "UiAutomator2" (Android) or "XCUITest" (iOS), default: "UiAutomator2"
- app_package: App package name (if testing specific app)
- app_activity: App activity name (if testing specific app)

Response:
```json
{
  "success": true,
  "message": "Click performed at (500, 800)",
  "coordinates": {
    "x": 500,
    "y": 800
  },
  "device": "emulator-5554"
}
```

### Slide Action
POST /api/slide

Perform a slide/swipe gesture from start to end coordinates on a specific device.

Request:
```bash
curl -X POST http://localhost:5000/api/slide \
  -H "Content-Type: application/json" \
  -d '{
  "start_x": 800,
  "start_y": 1000,
  "end_x": 300,
  "end_y": 1000,
  "duration": 700,
  "device_name": "emulator-5554",
  "platform_name": "Android",
  "platform_version": "16",
  "automation_name": "UiAutomator2"
}
'
```

Required parameters:
- start_x, start_y: Starting coordinates
- end_x, end_y: Ending coordinates
- device_name: Device identifier
- platform_name: "Android" or "iOS"
- platform_version: Platform version

Optional parameters:
- duration: Duration in milliseconds (default: 1000ms, range: 100-10000ms)
- automation_name: "UiAutomator2" (Android) or "XCUITest" (iOS), default: "UiAutomator2"
- app_package: App package name (if testing specific app)
- app_activity: App activity name (if testing specific app)

Response:
```json
{
  "success": true,
  "message": "Slide performed from (500, 1000) to (500, 500)",
  "start": {
    "x": 500,
    "y": 1000
  },
  "end": {
    "x": 500,
    "y": 500
  },
  "duration": 1000,
  "device": "emulator-5554"
}
```

## Testing

```bash
python -m pytest tests/
# OR
python -m unittest tests.test_device_routes
```

## Key Features

- Clean Architecture: Layered design with separation of concerns
- Request Validation: Marshmallow schemas for input validation
- Error Handling: Multi-layer error handling for better debugging
- Singleton Pattern: Single Appium driver connection management
- CORS Enabled: Cross-origin requests supported
- Backward Compatible: Supports both Appium 1.x and 2.x
