import uuid
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

def generate_booking_id():
    """Generate unique booking ID"""
    return f"BK{uuid.uuid4().hex[:8].upper()}"

def send_booking_confirmation(booking):
    """Send booking confirmation email"""
    try:
        subject = f'Booking Confirmed - {booking.booking_id}'
        html_message = render_to_string('emails/booking_confirmation.html', {'booking': booking})
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL or 'noreply@driveease.com',
            [booking.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        print(f"✅ Booking confirmation email sent to {booking.user.email}")
        return True
    except Exception as e:
        print(f"❌ Error sending booking confirmation email: {str(e)}")
        return False

def send_payment_confirmation(payment):
    """Send payment confirmation email"""
    try:
        subject = f'Payment Confirmed - {payment.payment_id}'
        html_message = render_to_string('emails/payment_confirmation.html', {'payment': payment})
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL or 'noreply@driveease.com',
            [payment.booking.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        print(f"✅ Payment confirmation email sent to {payment.booking.user.email}")
        return True
    except Exception as e:
        print(f"❌ Error sending payment confirmation email: {str(e)}")
        return False

def send_booking_status_update(booking):
    """Send booking status update email"""
    try:
        subject = f'Booking Status Update - {booking.booking_id}'
        html_message = render_to_string('emails/booking_status_update.html', {'booking': booking})
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL or 'noreply@driveease.com',
            [booking.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        print(f"✅ Booking status update email sent to {booking.user.email}")
        return True
    except Exception as e:
        print(f"❌ Error sending booking status update email: {str(e)}")
        return False