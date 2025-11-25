from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app.models.schemas import ClickSchema, SlideSchema
from app.services.appium_service import AppiumService
import logging

logger = logging.getLogger(__name__)

device_bp = Blueprint('device', __name__)
appium_service = AppiumService()

click_schema = ClickSchema()
slide_schema = SlideSchema()


@device_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Optional device parameters from query string
        device_name = request.args.get('device_name')
        platform_name = request.args.get('platform_name')
        platform_version = request.args.get('platform_version')
        
        device_info = appium_service.get_device_info(
            device_name=device_name,
            platform_name=platform_name,
            platform_version=platform_version
        )
        return jsonify({
            'status': 'healthy',
            'api': 'running',
            'device': device_info
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'api': 'running',
            'error': str(e)
        }), 500


@device_bp.route('/click', methods=['POST'])
def click():
    """Execute click action at specified coordinates"""
    try:
        # Validate request data
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        validated_data = click_schema.load(data)
        
        # Perform click action
        result = appium_service.perform_click(
            x=validated_data['x'],
            y=validated_data['y'],
            device_name=validated_data['device_name'],
            platform_name=validated_data['platform_name'],
            platform_version=validated_data['platform_version'],
            automation_name=validated_data.get('automation_name', 'UiAutomator2'),
            app_package=validated_data.get('app_package'),
            app_activity=validated_data.get('app_activity')
        )
        
        return jsonify(result), 200
        
    except ValidationError as e:
        return jsonify({'error': 'Validation failed', 'details': e.messages}), 400
    except Exception as e:
        logger.error(f"Click action failed: {str(e)}")
        return jsonify({'error': str(e)}), 500


@device_bp.route('/slide', methods=['POST'])
def slide():
    """Execute slide/swipe action"""
    try:
        # Validate request data
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        validated_data = slide_schema.load(data)
        
        # Perform slide action
        result = appium_service.perform_slide(
            start_x=validated_data['start_x'],
            start_y=validated_data['start_y'],
            end_x=validated_data['end_x'],
            end_y=validated_data['end_y'],
            duration=validated_data.get('duration', 1000),
            device_name=validated_data['device_name'],
            platform_name=validated_data['platform_name'],
            platform_version=validated_data['platform_version'],
            automation_name=validated_data.get('automation_name', 'UiAutomator2'),
            app_package=validated_data.get('app_package'),
            app_activity=validated_data.get('app_activity')
        )
        
        return jsonify(result), 200
        
    except ValidationError as e:
        return jsonify({'error': 'Validation failed', 'details': e.messages}), 400
    except Exception as e:
        logger.error(f"Slide action failed: {str(e)}")
        return jsonify({'error': str(e)}), 500

