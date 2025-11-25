from appium import webdriver
from app.config.settings import Config
import logging

logger = logging.getLogger(__name__)


class AppiumDriverManager:
    """Manages Appium WebDriver instance"""
    
    _driver = None
    _current_capabilities = None
    
    @classmethod
    def get_driver(cls, capabilities=None):
        """
        Get or create Appium driver instance
        
        Args:
            capabilities (dict): Device capabilities. If provided and different from current,
                                will reset and create new driver
        
        Returns:
            WebDriver: Appium WebDriver instance
        """
        if capabilities is None:
            raise ValueError("Device capabilities are required")
        
        # Normalize capabilities for comparison (sort keys, handle None values)
        normalized_caps = cls._normalize_capabilities(capabilities)
        normalized_current = cls._normalize_capabilities(cls._current_capabilities) if cls._current_capabilities else None
        
        # If capabilities provided and different from current, reset driver
        if normalized_caps != normalized_current:
            logger.info(f"Capabilities changed, resetting driver")
            cls.reset_driver()
            cls._current_capabilities = capabilities.copy()
        
        # Check if driver exists and is still valid
        if cls._driver is not None:
            if not cls.is_connected():
                logger.warning("Driver session expired, recreating driver")
                cls.reset_driver()
                cls._current_capabilities = None
        
        if cls._driver is None:
            cls._driver = cls._create_driver(capabilities)
            cls._current_capabilities = capabilities.copy()
        
        return cls._driver
    
    @staticmethod
    def _normalize_capabilities(capabilities):
        """Normalize capabilities dict for comparison"""
        if capabilities is None:
            return None
        # Create a sorted tuple of key-value pairs for comparison
        return tuple(sorted((k, v) for k, v in capabilities.items() if v is not None))
    
    @classmethod
    def _create_driver(cls, capabilities):
        """Create new Appium driver instance with given capabilities"""
        try:
            platform_name = capabilities.get('platformName', '').lower()
            
            # Try Appium 2.0+ options-based approach first
            try:
                if platform_name == 'android':
                    from appium.options.android import UiAutomator2Options
                    options = UiAutomator2Options()
                    options.platform_name = capabilities.get('platformName')
                    options.platform_version = capabilities.get('platformVersion')
                    options.device_name = capabilities.get('deviceName')
                    options.automation_name = capabilities.get('automationName', 'UiAutomator2')
                    if capabilities.get('appPackage'):
                        options.app_package = capabilities['appPackage']
                    if capabilities.get('appActivity'):
                        options.app_activity = capabilities['appActivity']
                    driver = webdriver.Remote(
                        command_executor=Config.APPIUM_SERVER_URL,
                        options=options
                    )
                else:  # iOS
                    from appium.options.ios import XCUITestOptions
                    options = XCUITestOptions()
                    options.platform_name = capabilities.get('platformName')
                    options.platform_version = capabilities.get('platformVersion')
                    options.device_name = capabilities.get('deviceName')
                    options.automation_name = capabilities.get('automationName', 'XCUITest')
                    driver = webdriver.Remote(
                        command_executor=Config.APPIUM_SERVER_URL,
                        options=options
                    )
            except (ImportError, AttributeError) as e:
                logger.warning(f"Appium 2.0+ options failed, falling back to 1.x: {str(e)}")
                # Fallback to Appium 1.x desired_capabilities approach
                driver = webdriver.Remote(
                    command_executor=Config.APPIUM_SERVER_URL,
                    desired_capabilities=capabilities
                )
            
            # Verify session was created
            try:
                session_id = driver.session_id
                if session_id:
                    logger.info(f"Appium driver created successfully for {capabilities.get('deviceName')} (session: {session_id})")
                else:
                    logger.warning("Driver created but session_id is None")
            except Exception as e:
                logger.warning(f"Could not verify session after driver creation: {str(e)}")
            
            return driver
        except Exception as e:
            logger.error(f"Failed to create Appium driver: {str(e)}")
            raise
    
    @classmethod
    def close_driver(cls):
        """Close and cleanup driver instance"""
        if cls._driver is not None:
            try:
                cls._driver.quit()
                logger.info("Appium driver closed successfully")
            except Exception as e:
                logger.error(f"Error closing driver: {str(e)}")
            finally:
                cls._driver = None
    
    @classmethod
    def is_connected(cls):
        """Check if driver is connected and session is valid"""
        if cls._driver is None:
            return False
        try:
            # Try to get session ID to verify connection
            # If session is invalid, this will raise an exception
            session_id = cls._driver.session_id
            if session_id is None:
                return False
            # Try a simple operation to verify session is active
            try:
                cls._driver.current_package
                return True
            except Exception:
                # Session might be expired
                return False
        except Exception:
            return False
    
    @classmethod
    def reset_driver(cls):
        """Reset driver connection"""
        cls.close_driver()
        cls._driver = None
        cls._current_capabilities = None

