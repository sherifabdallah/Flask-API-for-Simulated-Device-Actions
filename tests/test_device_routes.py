import unittest
from unittest.mock import patch, MagicMock
from app import create_app
from app.config.settings import Config


class DeviceRoutesTestCase(unittest.TestCase):
    """Test cases for device routes"""
    
    def setUp(self):
        self.app = create_app(Config)
        self.client = self.app.test_client()
        self.app.config['TESTING'] = True
    
    def test_health_check(self):
        """Test health check endpoint without device parameters"""
        with patch('app.routes.device_routes.appium_service.get_device_info') as mock_info:
            mock_info.return_value = {
                'connected': False,
                'message': 'Provide device_name, platform_name, and platform_version to check connection.'
            }
            
            response = self.client.get('/api/health')
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertEqual(data['status'], 'healthy')
            self.assertEqual(data['api'], 'running')
            self.assertIn('device', data)
    
    def test_health_check_with_device(self):
        """Test health check endpoint with device parameters"""
        with patch('app.routes.device_routes.appium_service.get_device_info') as mock_info:
            mock_info.return_value = {
                'connected': True,
                'device_name': 'test-device',
                'platform_name': 'Android',
                'platform_version': '11.0'
            }
            
            response = self.client.get('/api/health?device_name=test-device&platform_name=Android&platform_version=11.0')
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertEqual(data['status'], 'healthy')
            self.assertEqual(data['api'], 'running')
            self.assertTrue(data['device']['connected'])
            mock_info.assert_called_once_with(
                device_name='test-device',
                platform_name='Android',
                platform_version='11.0'
            )
    
    def test_click_endpoint_success(self):
        """Test click endpoint with valid data"""
        with patch('app.routes.device_routes.appium_service.perform_click') as mock_click:
            mock_click.return_value = {
                'success': True,
                'message': 'Click performed at (500, 800)',
                'coordinates': {'x': 500, 'y': 800},
                'device': 'test-device'
            }
            
            request_data = {
                'x': 500,
                'y': 800,
                'device_name': 'test-device',
                'platform_name': 'Android',
                'platform_version': '11.0'
            }
            
            response = self.client.post(
                '/api/click',
                json=request_data,
                content_type='application/json'
            )
            
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data['success'])
            mock_click.assert_called_once_with(
                x=500,
                y=800,
                device_name='test-device',
                platform_name='Android',
                platform_version='11.0',
                automation_name='UiAutomator2',
                app_package=None,
                app_activity=None
            )
    
    def test_click_endpoint_validation_error(self):
        """Test click endpoint with invalid coordinates"""
        response = self.client.post(
            '/api/click',
            json={
                'x': -1,
                'y': 800,
                'device_name': 'test-device',
                'platform_name': 'Android',
                'platform_version': '11.0'
            },
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
    
    def test_click_endpoint_missing_device_params(self):
        """Test click endpoint with missing device parameters"""
        response = self.client.post(
            '/api/click',
            json={'x': 500, 'y': 800},
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
        self.assertIn('device_name', str(data))
    
    def test_slide_endpoint_success(self):
        """Test slide endpoint with valid data"""
        with patch('app.routes.device_routes.appium_service.perform_slide') as mock_slide:
            mock_slide.return_value = {
                'success': True,
                'message': 'Slide performed',
                'start': {'x': 500, 'y': 1000},
                'end': {'x': 500, 'y': 500},
                'duration': 1000,
                'device': 'test-device'
            }
            
            request_data = {
                'start_x': 500,
                'start_y': 1000,
                'end_x': 500,
                'end_y': 500,
                'duration': 1000,
                'device_name': 'test-device',
                'platform_name': 'Android',
                'platform_version': '11.0'
            }
            
            response = self.client.post(
                '/api/slide',
                json=request_data,
                content_type='application/json'
            )
            
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data['success'])
            mock_slide.assert_called_once_with(
                start_x=500,
                start_y=1000,
                end_x=500,
                end_y=500,
                duration=1000,
                device_name='test-device',
                platform_name='Android',
                platform_version='11.0',
                automation_name='UiAutomator2',
                app_package=None,
                app_activity=None
            )
    
    def test_slide_endpoint_missing_duration(self):
        """Test slide endpoint with default duration"""
        with patch('app.routes.device_routes.appium_service.perform_slide') as mock_slide:
            mock_slide.return_value = {'success': True}
            
            request_data = {
                'start_x': 500,
                'start_y': 1000,
                'end_x': 500,
                'end_y': 500,
                'device_name': 'test-device',
                'platform_name': 'Android',
                'platform_version': '11.0'
            }
            
            response = self.client.post(
                '/api/slide',
                json=request_data,
                content_type='application/json'
            )
            
            self.assertEqual(response.status_code, 200)
            mock_slide.assert_called_once_with(
                start_x=500,
                start_y=1000,
                end_x=500,
                end_y=500,
                duration=1000,
                device_name='test-device',
                platform_name='Android',
                platform_version='11.0',
                automation_name='UiAutomator2',
                app_package=None,
                app_activity=None
            )
    
    def test_slide_endpoint_missing_device_params(self):
        """Test slide endpoint with missing device parameters"""
        response = self.client.post(
            '/api/slide',
            json={
                'start_x': 500,
                'start_y': 1000,
                'end_x': 500,
                'end_y': 500
            },
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
        self.assertIn('device_name', str(data))


if __name__ == '__main__':
    unittest.main()

