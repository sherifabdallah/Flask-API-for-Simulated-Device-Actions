import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Appium server settings
    APPIUM_SERVER_URL = os.getenv('APPIUM_SERVER_URL', 'http://localhost:4723')
    
    # Connection timeout
    DRIVER_TIMEOUT = int(os.getenv('DRIVER_TIMEOUT', '30'))

