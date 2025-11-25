from marshmallow import Schema, fields, validate, ValidationError


class DeviceSchema(Schema):
    """Schema for device selection parameters"""
    device_name = fields.String(required=True, validate=validate.Length(min=1))
    platform_name = fields.String(
        required=True, 
        validate=validate.OneOf(['Android', 'iOS'])
    )
    platform_version = fields.String(required=True, validate=validate.Length(min=1))
    automation_name = fields.String(
        required=False,
        missing='UiAutomator2',
        validate=validate.OneOf(['UiAutomator2', 'XCUITest'])
    )
    app_package = fields.String(required=False, missing=None, allow_none=True)
    app_activity = fields.String(required=False, missing=None, allow_none=True)


class ClickSchema(Schema):
    """Schema for click action request"""
    x = fields.Integer(required=True, validate=validate.Range(min=0))
    y = fields.Integer(required=True, validate=validate.Range(min=0))
    device_name = fields.String(required=True, validate=validate.Length(min=1))
    platform_name = fields.String(
        required=True, 
        validate=validate.OneOf(['Android', 'iOS'])
    )
    platform_version = fields.String(required=True, validate=validate.Length(min=1))
    automation_name = fields.String(
        required=False,
        missing='UiAutomator2',
        validate=validate.OneOf(['UiAutomator2', 'XCUITest'])
    )
    app_package = fields.String(required=False, missing=None, allow_none=True)
    app_activity = fields.String(required=False, missing=None, allow_none=True)


class SlideSchema(Schema):
    """Schema for slide action request"""
    start_x = fields.Integer(required=True, validate=validate.Range(min=0))
    start_y = fields.Integer(required=True, validate=validate.Range(min=0))
    end_x = fields.Integer(required=True, validate=validate.Range(min=0))
    end_y = fields.Integer(required=True, validate=validate.Range(min=0))
    duration = fields.Integer(
        required=False, 
        missing=1000, 
        validate=validate.Range(min=100, max=10000)
    )
    device_name = fields.String(required=True, validate=validate.Length(min=1))
    platform_name = fields.String(
        required=True, 
        validate=validate.OneOf(['Android', 'iOS'])
    )
    platform_version = fields.String(required=True, validate=validate.Length(min=1))
    automation_name = fields.String(
        required=False,
        missing='UiAutomator2',
        validate=validate.OneOf(['UiAutomator2', 'XCUITest'])
    )
    app_package = fields.String(required=False, missing=None, allow_none=True)
    app_activity = fields.String(required=False, missing=None, allow_none=True)

