from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import User, Car, CarImage, Booking, Payment, Review, Contact, AuditLog

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['email', 'full_name', 'phone', 'is_verified', 'is_active', 'date_joined']
    list_filter = ['is_verified', 'is_active', 'is_staff']
    search_fields = ['email', 'full_name', 'phone']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'phone', 'driving_license', 'address', 'profile_pic')}),
        ('Permissions', {'fields': ('is_active', 'is_verified', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'phone', 'password1', 'password2'),
        }),
    )

class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 3

class CarAdmin(admin.ModelAdmin):
    list_display = ['car_name', 'brand', 'model_year', 'category', 'price_per_day', 'availability_status']
    list_filter = ['category', 'transmission', 'fuel_type', 'availability_status']
    search_fields = ['car_name', 'brand']
    inlines = [CarImageInline]
    
    def image_tag(self, obj):
        if obj.main_image:
            return format_html('<img src="{}" width="50" height="50" />'.format(obj.main_image.url))
        return "-"
    image_tag.short_description = 'Image'

class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'user', 'car', 'pickup_date', 'drop_date', 'total_price', 'status', 'payment_status']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['booking_id', 'user__email', 'car__car_name']
    readonly_fields = ['booking_id', 'total_days', 'total_price']

class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_id', 'booking', 'amount', 'payment_method', 'status', 'transaction_date']
    list_filter = ['payment_method', 'status', 'transaction_date']
    search_fields = ['payment_id', 'booking__booking_id']

class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'car', 'rating', 'date']
    list_filter = ['rating', 'date']

class ContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'created_at', 'is_resolved']
    list_filter = ['is_resolved', 'created_at']
    search_fields = ['name', 'email']

class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['admin_user', 'action', 'target_object', 'object_id', 'timestamp']
    list_filter = ['action', 'timestamp']
    readonly_fields = ['admin_user', 'action', 'target_object', 'object_id', 'details', 'timestamp']

admin.site.register(User, CustomUserAdmin)
admin.site.register(Car, CarAdmin)
admin.site.register(Booking, BookingAdmin)
admin.site.register(Payment, PaymentAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(Contact, ContactAdmin)
admin.site.register(AuditLog, AuditLogAdmin)