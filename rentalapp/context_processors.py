from .models import Car

def site_settings(request):
    """Context processor for global site settings"""
    return {
        'site_name': 'DriveEase Rentals',
        'site_tagline': 'Drive Your Journey with Confidence',
        'copyright_year': '2026',
        'developer_name': 'Ganesh-45',
        'total_cars_count': Car.objects.filter(availability_status=True).count(),
    }