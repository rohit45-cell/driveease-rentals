import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

def validate_indian_phone_number(value):
    """Validate Indian phone number"""
    pattern = r'^[6-9]\d{9}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('%(value)s is not a valid Indian phone number. It must be 10 digits starting with 6,7,8, or 9.'),
            params={'value': value},
        )

def validate_driving_license(value):
    """Validate Indian driving license number"""
    # Basic format: HR-0619850034761 or HR06 19850034761
    pattern = r'^[A-Z]{2}-\d{2}-\d{11}$|^[A-Z]{2}\d{2}\s?\d{11}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('Please enter a valid driving license number.'),
            params={'value': value},
        )

def validate_pincode(value):
    """Validate Indian PIN code"""
    pattern = r'^[1-9][0-9]{5}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('Please enter a valid 6-digit PIN code.'),
            params={'value': value},
        )