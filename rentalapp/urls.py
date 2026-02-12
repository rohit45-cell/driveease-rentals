from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Public URLs
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('cars/', views.cars, name='cars'),
    path('car/<int:car_id>/', views.car_detail, name='car_detail'),
    path('contact/', views.contact, name='contact'),
    path('pricing/', views.pricing, name='pricing'),
    path('terms/', views.terms, name='terms'),
    path('privacy/', views.privacy, name='privacy'),
    
    # Authentication URLs
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password, name='change_password'),
    
    # Password Reset URLs
    path('password-reset/',
         auth_views.PasswordResetView.as_view(
             template_name='password_reset.html',
             form_class=views.CustomPasswordResetForm
         ),
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='password_reset_done.html'
         ),
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='password_reset_confirm.html',
             form_class=views.CustomSetPasswordForm
         ),
         name='password_reset_confirm'),
    path('password-reset-complete/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='password_reset_complete.html'
         ),
         name='password_reset_complete'),
    
    # User Dashboard URLs
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('bookings/', views.booking_history, name='booking_history'),
    path('booking/<str:booking_id>/', views.booking_detail, name='booking_detail'),
    path('book-car/<int:car_id>/', views.book_car, name='book_car'),
    path('payment/<str:booking_id>/', views.make_payment, name='make_payment'),
    path('cancel-booking/<str:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('download-invoice/<str:booking_id>/', views.download_invoice, name='download_invoice'),
    path('add-review/<int:car_id>/', views.add_review, name='add_review'),
    
    # ============================================
    # ADMIN DASHBOARD
    # ============================================
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # ============================================
    # ADMIN CAR MANAGEMENT - COMPLETE CRUD
    # ============================================
    path('manage-cars/', views.manage_cars, name='manage_cars'),
    path('add-car/', views.add_car, name='add_car'),
    path('edit-car/<int:car_id>/', views.edit_car, name='edit_car'),
    path('delete-car/<int:car_id>/', views.delete_car, name='delete_car'),
    path('delete-car-image/<int:image_id>/', views.delete_car_image, name='delete_car_image'),
    path('toggle-car-availability/<int:car_id>/', views.toggle_car_availability, name='toggle_car_availability'),
    
    # ============================================
    # ADMIN USER MANAGEMENT - COMPLETE CRUD
    # ============================================
    path('manage-users/', views.manage_users, name='manage_users'),
    path('toggle-user-status/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('toggle-user-verification/<int:user_id>/', views.toggle_user_verification, name='toggle_user_verification'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('user-details/<int:user_id>/', views.view_user_details, name='view_user_details'),
    path('make-user-admin/<int:user_id>/', views.make_user_admin, name='make_user_admin'),
    path('remove-admin/<int:user_id>/', views.remove_admin, name='remove_admin'),
    
    # ============================================
    # ADMIN BOOKING MANAGEMENT - COMPLETE CRUD
    # ============================================
    path('manage-bookings/', views.manage_bookings, name='manage_bookings'),
    path('booking-approval/<str:booking_id>/', views.booking_approval, name='booking_approval'),
    path('delete-booking/<str:booking_id>/', views.delete_booking, name='delete_booking'),
    
    # ============================================
    # ADMIN PAYMENT MANAGEMENT - COMPLETE CRUD
    # ============================================
    path('manage-payments/', views.manage_payments, name='manage_payments'),
    path('payment-details/<str:payment_id>/', views.payment_details, name='payment_details'),
    path('delete-payment/<str:payment_id>/', views.delete_payment, name='delete_payment'),
    
    # ============================================
    # ADMIN REVIEW MANAGEMENT - COMPLETE CRUD
    # ============================================
    path('manage-reviews/', views.manage_reviews, name='manage_reviews'),
    path('delete-review/<int:review_id>/', views.delete_review, name='delete_review'),
    
    # ============================================
    # ADMIN REPORTS
    # ============================================
    path('reports/', views.reports, name='reports'),
    path('download-report/<str:report_type>/', views.download_report, name='download_report'),
    
    # ============================================
    # ADMIN AUDIT LOGS
    # ============================================
    path('audit-logs/', views.audit_logs, name='audit_logs'),
    path('clear-audit-logs/', views.clear_audit_logs, name='clear_audit_logs'),
    
    # ============================================
    # ADMIN CONTACT MANAGEMENT
    # ============================================
    path('manage-contacts/', views.manage_contacts, name='manage_contacts'),
    path('toggle-contact-status/<int:contact_id>/', views.toggle_contact_status, name='toggle_contact_status'),
    path('delete-contact/<int:contact_id>/', views.delete_contact, name='delete_contact'),
]