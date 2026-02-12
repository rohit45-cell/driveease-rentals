from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Booking, Payment
from .utils import send_booking_confirmation, send_payment_confirmation, send_booking_status_update

@receiver(post_save, sender=Booking)
def booking_post_save(sender, instance, created, **kwargs):
    try:
        if created:
            send_booking_confirmation(instance)
        else:
            # Check if status changed
            try:
                old_instance = Booking.objects.get(pk=instance.pk)
                if old_instance.status != instance.status:
                    send_booking_status_update(instance)
            except Booking.DoesNotExist:
                pass
    except Exception as e:
        print(f"Error in booking_post_save signal: {str(e)}")

@receiver(post_save, sender=Payment)
def payment_post_save(sender, instance, created, **kwargs):
    try:
        if created and instance.status == 'SUCCESS':
            send_payment_confirmation(instance)
    except Exception as e:
        print(f"Error in payment_post_save signal: {str(e)}")