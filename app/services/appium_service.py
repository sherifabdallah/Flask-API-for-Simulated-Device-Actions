from app.drivers.appium_driver import AppiumDriverManager
from selenium.webdriver.common.actions.action_builder import ActionBuilder
import subprocess
import logging

logger = logging.getLogger(__name__)

class AppiumService:
    """Service layer for Appium operations"""

    def __init__(self):
        self.driver_manager = AppiumDriverManager()

    # Build capabilities
    def _get_capabilities(self, device_name, platform_name, platform_version,
                          automation_name='UiAutomator2', app_package=None, app_activity=None):
        capabilities = {
            'platformName': platform_name,
            'platformVersion': platform_version,
            'deviceName': device_name,
            'automationName': automation_name
        }
        if app_package:
            capabilities['appPackage'] = app_package
        if app_activity:
            capabilities['appActivity'] = app_activity
        return capabilities

    # Perform a tap/click
    def perform_click(self, x, y, device_name, platform_name, platform_version,
                      automation_name='UiAutomator2', app_package=None, app_activity=None):
        try:
            capabilities = self._get_capabilities(device_name, platform_name, platform_version,
                                                  automation_name, app_package, app_activity)
            driver = self.driver_manager.get_driver(capabilities)

            try:
                driver.tap([(x, y)])
            except Exception as click_error:
                if "session" in str(click_error).lower():
                    logger.warning(f"Session error detected, resetting driver: {click_error}")
                    self.driver_manager.reset_driver()
                    driver = self.driver_manager.get_driver(capabilities)
                    driver.tap([(x, y)])
                else:
                    raise

            logger.info(f"Click performed at ({x}, {y}) on {device_name}")
            return {
                'success': True,
                'message': f'Click performed at ({x}, {y})',
                'coordinates': {'x': x, 'y': y},
                'device': device_name
            }

        except Exception as e:
            logger.error(f"Error performing click: {e}")
            raise Exception(f"Failed to perform click: {e}")

    # Perform a swipe/slide
    def perform_slide(self, start_x, start_y, end_x, end_y, duration=700,
                    device_name=None, platform_name=None, platform_version=None,
                    automation_name='UiAutomator2', app_package=None, app_activity=None):
        try:
            capabilities = self._get_capabilities(device_name, platform_name, platform_version,
                                                automation_name, app_package, app_activity)
            driver = self.driver_manager.get_driver(capabilities)

            # Use ADB shell input swipe command - most reliable way to avoid long press issues
            # This bypasses Appium/Selenium action chains entirely
            try:
                # Find ADB executable
                import os
                adb_paths = [
                    os.path.expanduser(r"~\AppData\Local\Android\Sdk\platform-tools\adb.exe"),
                    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "platform-tools", "adb.exe"),
                    os.path.join(os.environ.get("ANDROID_HOME", ""), "platform-tools", "adb.exe") if os.environ.get("ANDROID_HOME") else None,
                    "adb"  # If in PATH
                ]
                
                adb_exe = None
                for path in adb_paths:
                    if not path:
                        continue
                    try:
                        if path == "adb":
                            # Try if adb is in PATH
                            result = subprocess.run(["adb", "version"], 
                                                  capture_output=True, 
                                                  timeout=2)
                            if result.returncode == 0:
                                adb_exe = "adb"
                                break
                        else:
                            if os.path.exists(path):
                                adb_exe = path
                                break
                    except Exception:
                        continue
                
                if adb_exe:
                    # Execute ADB swipe command: adb -s DEVICE shell input swipe x1 y1 x2 y2 duration
                    # Duration in ADB is in milliseconds
                    cmd = [
                        adb_exe,
                        "-s", device_name,
                        "shell", "input", "swipe",
                        str(start_x), str(start_y),
                        str(end_x), str(end_y),
                        str(duration)
                    ]
                    result = subprocess.run(cmd, capture_output=True, timeout=5)
                    if result.returncode == 0:
                        logger.info(f"ADB swipe executed successfully")
                    else:
                        raise Exception(f"ADB swipe failed: {result.stderr.decode()}")
                else:
                    raise Exception("ADB not found")
                    
            except Exception as adb_error:
                # Fallback to Appium methods if ADB not available
                logger.warning(f"ADB swipe failed, trying Appium methods: {adb_error}")
                try:
                    # Try Appium's mobile swipeGesture command (Appium 2.0)
                    driver.execute_script("mobile: swipeGesture", {
                        "left": min(start_x, end_x),
                        "top": min(start_y, end_y),
                        "width": abs(end_x - start_x),
                        "height": abs(end_y - start_y),
                        "direction": "left" if end_x < start_x else "right",
                        "percent": 1.0,
                        "speed": 1000 / duration  # speed is pixels per second
                    })
                except Exception as mobile_error:
                    # Final fallback: ActionBuilder
                    logger.warning(f"Mobile swipeGesture failed, using ActionBuilder: {mobile_error}")
                    actions = ActionBuilder(driver)
                    actions.add_pointer_input("touch", "finger")
                    actions.pointer_action.move_to_location(start_x, start_y)
                    actions.pointer_action.pointer_down()
                    delta_x = end_x - start_x
                    delta_y = end_y - start_y
                    actions.pointer_action.move_by(delta_x, delta_y)
                    actions.pointer_action.pointer_up()
                    actions.perform()

            logger.info(f"Slide performed from ({start_x},{start_y}) to ({end_x},{end_y}) on {device_name}")
            return {
                'success': True,
                'message': f"Slide performed from ({start_x},{start_y}) to ({end_x},{end_y})",
                'start': {'x': start_x, 'y': start_y},
                'end': {'x': end_x, 'y': end_y},
                'duration': duration,
                'device': device_name
            }

        except Exception as e:
            logger.error(f"Error performing slide: {e}")
            raise Exception(f"Failed to perform slide: {e}")

    # Get device info
    def get_device_info(self, device_name=None, platform_name=None, platform_version=None):
        if device_name and platform_name and platform_version:
            try:
                capabilities = self._get_capabilities(device_name, platform_name, platform_version)
                driver = self.driver_manager.get_driver(capabilities)
                return {
                    'connected': True,
                    'device_name': driver.capabilities.get('deviceName', 'Unknown'),
                    'platform_name': driver.capabilities.get('platformName', 'Unknown'),
                    'platform_version': driver.capabilities.get('platformVersion', 'Unknown')
                }
            except Exception as e:
                logger.error(f"Error getting device info for {device_name}: {e}")
                return {'connected': False, 'error': str(e)}

        return {
            'connected': False,
            'message': 'Provide device_name, platform_name, and platform_version to check connection.'
        }
