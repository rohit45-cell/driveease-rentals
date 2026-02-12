from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction, models
from django.db.models import Q, Sum, Count, Avg
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
import csv
import json
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
import os
import uuid

from .models import User, Car, Booking, Payment, Review, Contact, AuditLog, CarImage
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm,
    CarForm, BookingForm, PaymentForm, ReviewForm, ContactForm,
    CustomPasswordChangeForm, CustomPasswordResetForm, CustomSetPasswordForm,
    CarImageForm
)

# ============================================
# HELPER FUNCTIONS
# ============================================

def is_admin(user):
    """Check if user is admin or superuser"""
    return user.is_staff or user.is_superuser

def send_booking_confirmation_email(booking):
    """Send booking confirmation email"""
    try:
        from .utils import send_booking_confirmation
        return send_booking_confirmation(booking)
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False

# ============================================
# PUBLIC VIEWS
# ============================================

def home(request):
    """Home page view"""
    featured_cars = Car.objects.filter(availability_status=True)[:6]
    context = {
        'featured_cars': featured_cars,
        'total_cars': Car.objects.count(),
        'happy_customers': User.objects.filter(is_active=True, bookings__isnull=False).distinct().count(),
        'years_experience': 5,
    }
    return render(request, 'home.html', context)

def about(request):
    """About page view"""
    return render(request, 'about.html')

def cars(request):
    """Cars listing page with filters"""
    cars_list = Car.objects.all()
    
    # Filtering
    category = request.GET.get('category')
    transmission = request.GET.get('transmission')
    fuel_type = request.GET.get('fuel_type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    search = request.GET.get('search')
    
    if category:
        cars_list = cars_list.filter(category=category)
    if transmission:
        cars_list = cars_list.filter(transmission=transmission)
    if fuel_type:
        cars_list = cars_list.filter(fuel_type=fuel_type)
    if min_price:
        cars_list = cars_list.filter(price_per_day__gte=min_price)
    if max_price:
        cars_list = cars_list.filter(price_per_day__lte=max_price)
    if search:
        cars_list = cars_list.filter(
            Q(car_name__icontains=search) | 
            Q(brand__icontains=search) |
            Q(description__icontains=search)
        )
    
    context = {
        'cars': cars_list,
        'categories': Car.CATEGORY_CHOICES,
        'transmissions': Car.TRANSMISSION_CHOICES,
        'fuel_types': Car.FUEL_CHOICES,
    }
    return render(request, 'cars.html', context)

def car_detail(request, car_id):
    """Car detail page"""
    car = get_object_or_404(Car, id=car_id)
    reviews = Review.objects.filter(car=car).order_by('-date')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    gallery_images = car.gallery_images.all()
    
    user_review = None
    if request.user.is_authenticated:
        try:
            user_review = Review.objects.get(user=request.user, car=car)
        except Review.DoesNotExist:
            pass
    
    context = {
        'car': car,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'gallery_images': gallery_images,
        'user_review': user_review,
    }
    return render(request, 'car_detail.html', context)

def contact(request):
    """Contact page with form"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for contacting us! We will get back to you soon.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})

def pricing(request):
    """Pricing page"""
    cars = Car.objects.filter(availability_status=True).order_by('price_per_day')
    return render(request, 'pricing.html', {'cars': cars})

def terms(request):
    """Terms and conditions page"""
    return render(request, 'terms.html')

def privacy(request):
    """Privacy policy page"""
    return render(request, 'privacy.html')

# ============================================
# AUTHENTICATION VIEWS
# ============================================

def signup(request):
    """User registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.full_name}! Your account has been created successfully.')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    """User login"""
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.full_name}!')
                    if is_admin(user):
                        return redirect('admin_dashboard')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Your account is inactive. Please contact admin.')
            else:
                messages.error(request, 'Invalid email or password.')
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def change_password(request):
    """Change password"""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile')
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'password_change.html', {'form': form})

# ============================================
# USER DASHBOARD VIEWS
# ============================================

@login_required
def dashboard(request):
    """User dashboard with statistics and charts"""
    user = request.user
    
    # Get user statistics
    total_bookings = Booking.objects.filter(user=user).count()
    active_bookings = Booking.objects.filter(
        user=user, 
        status__in=['PENDING', 'APPROVED']
    ).count()
    completed_bookings = Booking.objects.filter(user=user, status='COMPLETED').count()
    cancelled_bookings = Booking.objects.filter(user=user, status='CANCELLED').count()
    rejected_bookings = Booking.objects.filter(user=user, status='REJECTED').count()
    
    total_spent = Payment.objects.filter(
        booking__user=user, 
        status='SUCCESS'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Get recent bookings
    recent_bookings = Booking.objects.filter(user=user).order_by('-created_at')[:5]
    
    # Prepare chart data for booking status
    booking_status_data = {
        'labels': ['Pending', 'Approved', 'Completed', 'Cancelled', 'Rejected'],
        'data': [
            Booking.objects.filter(user=user, status='PENDING').count(),
            Booking.objects.filter(user=user, status='APPROVED').count(),
            Booking.objects.filter(user=user, status='COMPLETED').count(),
            Booking.objects.filter(user=user, status='CANCELLED').count(),
            Booking.objects.filter(user=user, status='REJECTED').count(),
        ]
    }
    
    # Monthly spending data - Last 6 months
    monthly_spending = []
    months = []
    today = date.today()
    
    for i in range(5, -1, -1):
        month_date = today - timedelta(days=30*i)
        month_str = month_date.strftime('%b %Y')
        months.append(month_str)
        
        # Get first and last day of month
        year = month_date.year
        month = month_date.month
        
        month_spent = Payment.objects.filter(
            booking__user=user,
            status='SUCCESS',
            transaction_date__year=year,
            transaction_date__month=month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        monthly_spending.append(float(month_spent))
    
    context = {
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'rejected_bookings': rejected_bookings,
        'total_spent': total_spent,
        'recent_bookings': recent_bookings,
        'booking_status_data': json.dumps(booking_status_data),
        'months': json.dumps(months),
        'monthly_spending': json.dumps(monthly_spending),
    }
    return render(request, 'user/dashboard.html', context)

@login_required
def profile(request):
    """User profile page"""
    return render(request, 'user/profile.html', {'user': request.user})

@login_required
def edit_profile(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'user/edit_profile.html', {'form': form})

@login_required
def booking_history(request):
    """User booking history"""
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'user/booking_history.html', {'bookings': bookings})

@login_required
def booking_detail(request, booking_id):
    """Booking details page"""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    return render(request, 'user/booking_detail.html', {'booking': booking})

@login_required
def book_car(request, car_id):
    """Book a car"""
    car = get_object_or_404(Car, id=car_id, availability_status=True)
    
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    booking = form.save(commit=False)
                    booking.user = request.user
                    booking.car = car
                    booking.booking_id = f"BK{str(uuid.uuid4())[:8].upper()}"
                    
                    # Calculate total days
                    pickup = booking.pickup_date
                    drop = booking.drop_date
                    booking.total_days = (drop - pickup).days
                    if booking.total_days <= 0:
                        booking.total_days = 1
                    
                    # Calculate total price
                    booking.total_price = booking.total_days * car.price_per_day
                    booking.status = 'PENDING'
                    booking.payment_status = 'PENDING'
                    booking.save()
                    
                    messages.success(request, 'Booking created successfully! Please complete payment.')
                    return redirect('make_payment', booking_id=booking.booking_id)
            except Exception as e:
                messages.error(request, f'Error creating booking: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = BookingForm()
        form.fields['pickup_location'].initial = 'DriveEase Rental Center, Main Branch'
        form.fields['drop_location'].initial = 'DriveEase Rental Center, Main Branch'
    
    return render(request, 'user/book_car.html', {'car': car, 'form': form})

@login_required
def make_payment(request, booking_id):
    """Make payment for booking"""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    
    if booking.payment_status == 'PAID':
        messages.info(request, 'Payment already completed for this booking.')
        return redirect('booking_detail', booking_id=booking.booking_id)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    payment = form.save(commit=False)
                    payment.booking = booking
                    payment.amount = booking.total_price
                    payment.payment_id = f"PAY{str(uuid.uuid4())[:8].upper()}"
                    payment.status = 'SUCCESS'
                    payment.save()
                    
                    booking.payment_status = 'PAID'
                    booking.status = 'APPROVED'
                    booking.save()
                    
                    send_booking_confirmation_email(booking)
                    messages.success(request, 'Payment successful! Your booking is confirmed.')
                    return redirect('booking_detail', booking_id=booking.booking_id)
            except Exception as e:
                messages.error(request, f'Payment failed: {str(e)}')
    else:
        form = PaymentForm()
    
    return render(request, 'user/make_payment.html', {'booking': booking, 'form': form})

@login_required
def cancel_booking(request, booking_id):
    """Cancel booking"""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    
    if booking.status in ['CANCELLED', 'COMPLETED', 'REJECTED']:
        messages.error(request, f'This booking cannot be cancelled as it is already {booking.status.lower()}.')
        return redirect('booking_detail', booking_id=booking.booking_id)
    
    if request.method == 'POST':
        booking.status = 'CANCELLED'
        if booking.payment_status == 'PAID':
            booking.payment_status = 'REFUNDED'
        booking.save()
        messages.success(request, 'Booking cancelled successfully.')
        return redirect('booking_history')
    
    return render(request, 'user/cancel_booking.html', {'booking': booking})

@login_required
def download_invoice(request, booking_id):
    """Download invoice as PDF"""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#0A2472'),
        alignment=TA_CENTER,
        spaceAfter=30
    )
    
    # Company Header
    header_text = "<font size=24 color='#0A2472'><b>DriveEase Rentals</b></font><br/>"
    header_text += "<font size=12>Drive Your Journey with Confidence</font><br/><br/>"
    header_text += "<font size=10>123 Luxury Avenue, Car City, CC 12345</font><br/>"
    header_text += "<font size=10>Phone: +91 98765 43210 | Email: info@driveease.com</font>"
    
    elements.append(Paragraph(header_text, title_style))
    elements.append(Spacer(1, 20))
    
    # Invoice Title
    invoice_title = f"<font size=16><b>INVOICE</b></font><br/><font size=12>#{booking.booking_id}</font>"
    elements.append(Paragraph(invoice_title, styles['Heading2']))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"Date: {timezone.now().strftime('%d-%m-%Y')}", styles['Normal']))
    elements.append(Spacer(1, 30))
    
    # Customer Details
    customer_data = [
        ['Customer Details:', 'Booking Details:'],
        [f"Name: {booking.user.full_name}", f"Booking ID: {booking.booking_id}"],
        [f"Email: {booking.user.email}", f"Pickup Date: {booking.pickup_date}"],
        [f"Phone: {booking.user.phone}", f"Drop Date: {booking.drop_date}"],
        [f"License: {booking.user.driving_license or 'N/A'}", f"Duration: {booking.total_days} days"],
    ]
    
    customer_table = Table(customer_data, colWidths=[3*inch, 3*inch])
    customer_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('SPAN', (0, 0), (0, 0)),
        ('SPAN', (1, 0), (1, 0)),
        ('FONTNAME', (0, 0), (1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(customer_table)
    elements.append(Spacer(1, 30))
    
    # Car Details
    car_details = f"""
    <b>Car Details:</b><br/>
    {booking.car.brand} {booking.car.car_name} ({booking.car.model_year})<br/>
    Category: {booking.car.get_category_display()} | Transmission: {booking.car.get_transmission_display()}<br/>
    Fuel: {booking.car.get_fuel_type_display()} | Seats: {booking.car.seats}
    """
    elements.append(Paragraph(car_details, styles['Normal']))
    elements.append(Spacer(1, 30))
    
    # Price Breakdown
    price_data = [
        ['Description', 'Details', 'Amount'],
        [f'Car Rental', f'{booking.car.car_name} - {booking.total_days} days', f'₹ {booking.total_price}'],
        ['', '', ''],
        ['', 'Total Amount:', f'₹ {booking.total_price}'],
    ]
    
    price_table = Table(price_data, colWidths=[3*inch, 2*inch, 2*inch])
    price_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0A2472')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (2, 1), (2, 3), 'RIGHT'),
        ('FONTNAME', (1, 3), (2, 3), 'Helvetica-Bold'),
        ('FONTSIZE', (1, 3), (2, 3), 12),
        ('TEXTCOLOR', (1, 3), (2, 3), colors.HexColor('#0A2472')),
        ('LINEABOVE', (0, 2), (-1, 2), 1, colors.black),
        ('LINEBELOW', (0, 3), (-1, 3), 2, colors.black),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(price_table)
    elements.append(Spacer(1, 30))
    
    # Payment Status
    payment = getattr(booking, 'payment', None)
    payment_status_text = f"""
    <b>Payment Status:</b> {booking.payment_status}<br/>
    <b>Payment Method:</b> {payment.payment_method if payment else 'N/A'}<br/>
    <b>Transaction Date:</b> {payment.transaction_date.strftime('%d-%m-%Y %H:%M') if payment else 'N/A'}
    """
    elements.append(Paragraph(payment_status_text, styles['Normal']))
    elements.append(Spacer(1, 30))
    
    # Footer
    footer_text = """
    <br/><br/>
    <font size=10>Thank you for choosing DriveEase Rentals!</font><br/>
    <font size=8>This is a system generated invoice. No signature required.</font><br/>
    <font size=8>© 2026 Ganesh-45. All rights reserved.</font>
    """
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{booking.booking_id}.pdf"'
    return response

@login_required
def add_review(request, car_id):
    """Add review for a car"""
    car = get_object_or_404(Car, id=car_id)
    
    existing_review = Review.objects.filter(user=request.user, car=car).first()
    if existing_review:
        messages.info(request, 'You have already reviewed this car.')
        return redirect('car_detail', car_id=car_id)
    
    has_completed_booking = Booking.objects.filter(
        user=request.user,
        car=car,
        status='COMPLETED'
    ).exists()
    
    if not has_completed_booking:
        messages.error(request, 'You can only review cars you have rented and completed.')
        return redirect('car_detail', car_id=car_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.car = car
            review.save()
            messages.success(request, 'Your review has been submitted successfully!')
            return redirect('car_detail', car_id=car_id)
    else:
        form = ReviewForm()
    
    return render(request, 'user/review_form.html', {'car': car, 'form': form})

# ============================================
# ADMIN DASHBOARD - COMPLETE WITH ALL STATISTICS
# ============================================

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard with complete statistics and charts"""
    
    # ========== CAR STATISTICS ==========
    total_cars = Car.objects.count()
    available_cars = Car.objects.filter(availability_status=True).count()
    booked_cars = Car.objects.filter(availability_status=False).count()
    
    # ========== USER STATISTICS ==========
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()
    verified_users = User.objects.filter(is_verified=True).count()
    unverified_users = User.objects.filter(is_verified=False).count()
    admin_users = User.objects.filter(is_staff=True).count()
    
    # ========== BOOKING STATISTICS ==========
    total_bookings = Booking.objects.count()
    pending_bookings = Booking.objects.filter(status='PENDING').count()
    approved_bookings = Booking.objects.filter(status='APPROVED').count()
    completed_bookings = Booking.objects.filter(status='COMPLETED').count()
    cancelled_bookings = Booking.objects.filter(status='CANCELLED').count()
    rejected_bookings = Booking.objects.filter(status='REJECTED').count()
    
    # ========== PAYMENT STATISTICS ==========
    total_payments = Payment.objects.count()
    successful_payments = Payment.objects.filter(status='SUCCESS').count()
    failed_payments = Payment.objects.filter(status='FAILED').count()
    pending_payments = Payment.objects.filter(status='PENDING').count()
    total_revenue = Payment.objects.filter(status='SUCCESS').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Payment method statistics
    upi_payments = Payment.objects.filter(payment_method='UPI', status='SUCCESS').count()
    card_payments = Payment.objects.filter(payment_method='CARD', status='SUCCESS').count()
    cash_payments = Payment.objects.filter(payment_method='CASH', status='SUCCESS').count()
    netbanking_payments = Payment.objects.filter(payment_method='NETBANKING', status='SUCCESS').count()
    
    # ========== REVIEW STATISTICS ==========
    total_reviews = Review.objects.count()
    avg_rating = Review.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    five_star_reviews = Review.objects.filter(rating=5).count()
    four_star_reviews = Review.objects.filter(rating=4).count()
    three_star_reviews = Review.objects.filter(rating=3).count()
    two_star_reviews = Review.objects.filter(rating=2).count()
    one_star_reviews = Review.objects.filter(rating=1).count()
    
    # ========== CHART DATA - MONTHLY REVENUE ==========
    monthly_revenue = []
    months = []
    today = date.today()
    
    for i in range(5, -1, -1):
        month_date = today - timedelta(days=30*i)
        month_str = month_date.strftime('%b %Y')
        months.append(month_str)
        
        year = month_date.year
        month = month_date.month
        
        month_revenue = Payment.objects.filter(
            status='SUCCESS',
            transaction_date__year=year,
            transaction_date__month=month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        monthly_revenue.append(float(month_revenue))
    
    # ========== CHART DATA - MOST BOOKED CARS ==========
    most_booked_cars = Car.objects.annotate(
        booking_count=Count('bookings')
    ).order_by('-booking_count')[:5]
    
    most_booked_labels = []
    most_booked_data = []
    for car in most_booked_cars:
        most_booked_labels.append(f"{car.brand} {car.car_name}")
        most_booked_data.append(car.booking_count)
    
    # ========== CHART DATA - BOOKING STATUS ==========
    booking_status_data = {
        'labels': ['Pending', 'Approved', 'Completed', 'Cancelled', 'Rejected'],
        'data': [
            pending_bookings,
            approved_bookings,
            completed_bookings,
            cancelled_bookings,
            rejected_bookings,
        ]
    }
    
    # ========== CHART DATA - CAR CATEGORY DISTRIBUTION ==========
    category_labels = []
    category_data = []
    for category_key, category_value in Car.CATEGORY_CHOICES:
        count = Car.objects.filter(category=category_key).count()
        if count > 0:
            category_labels.append(category_value)
            category_data.append(count)
    
    # ========== RECENT ACTIVITIES ==========
    recent_bookings = Booking.objects.all().order_by('-created_at')[:5]
    recent_users = User.objects.all().order_by('-date_joined')[:5]
    recent_payments = Payment.objects.all().order_by('-transaction_date')[:5]
    recent_reviews = Review.objects.all().order_by('-date')[:5]
    
    # ========== CONTEXT ==========
    context = {
        # Car Statistics
        'total_cars': total_cars,
        'available_cars': available_cars,
        'booked_cars': booked_cars,
        
        # User Statistics
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'verified_users': verified_users,
        'unverified_users': unverified_users,
        'admin_users': admin_users,
        
        # Booking Statistics
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'approved_bookings': approved_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'rejected_bookings': rejected_bookings,
        
        # Payment Statistics
        'total_payments': total_payments,
        'successful_payments': successful_payments,
        'failed_payments': failed_payments,
        'pending_payments': pending_payments,
        'total_revenue': total_revenue,
        'upi_payments': upi_payments,
        'card_payments': card_payments,
        'cash_payments': cash_payments,
        'netbanking_payments': netbanking_payments,
        
        # Review Statistics
        'total_reviews': total_reviews,
        'avg_rating': round(avg_rating, 1),
        'five_star_reviews': five_star_reviews,
        'four_star_reviews': four_star_reviews,
        'three_star_reviews': three_star_reviews,
        'two_star_reviews': two_star_reviews,
        'one_star_reviews': one_star_reviews,
        
        # Chart Data
        'months': json.dumps(months),
        'monthly_revenue': json.dumps(monthly_revenue),
        'most_booked_labels': json.dumps(most_booked_labels),
        'most_booked_data': json.dumps(most_booked_data),
        'booking_status_data': json.dumps(booking_status_data),
        'category_labels': json.dumps(category_labels),
        'category_data': json.dumps(category_data),
        
        # Recent Activities
        'recent_bookings': recent_bookings,
        'recent_users': recent_users,
        'recent_payments': recent_payments,
        'recent_reviews': recent_reviews,
    }
    
    return render(request, 'admin/admin_dashboard.html', context)

# ============================================
# ADMIN CAR MANAGEMENT - COMPLETE CRUD
# ============================================

@login_required
@user_passes_test(is_admin)
def manage_cars(request):
    """Manage cars - List all cars with filters"""
    cars = Car.objects.all().order_by('-created_at')
    
    total_cars = cars.count()
    available_cars = cars.filter(availability_status=True).count()
    booked_cars = cars.filter(availability_status=False).count()
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'available':
        cars = cars.filter(availability_status=True)
    elif status == 'booked':
        cars = cars.filter(availability_status=False)
    
    # Filter by category
    category = request.GET.get('category')
    if category:
        cars = cars.filter(category=category)
    
    # Search
    search = request.GET.get('search')
    if search:
        cars = cars.filter(
            Q(car_name__icontains=search) |
            Q(brand__icontains=search)
        )
    
    context = {
        'cars': cars,
        'total_cars': total_cars,
        'available_cars': available_cars,
        'booked_cars': booked_cars,
        'categories': Car.CATEGORY_CHOICES,
    }
    return render(request, 'admin/manage_cars.html', context)

@login_required
@user_passes_test(is_admin)
def add_car(request):
    """Add new car"""
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        gallery_files = request.FILES.getlist('gallery_images')
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    car = form.save()
                    
                    # Save gallery images
                    for img in gallery_files:
                        CarImage.objects.create(car=car, image=img)
                    
                    # Create audit log
                    AuditLog.objects.create(
                        admin_user=request.user,
                        action='CREATE',
                        target_object='Car',
                        object_id=str(car.id),
                        details=f'Added car: {car.brand} {car.car_name} ({car.model_year})'
                    )
                    
                    messages.success(request, f'Car "{car.brand} {car.car_name}" added successfully!')
                    return redirect('manage_cars')
            except Exception as e:
                messages.error(request, f'Error adding car: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CarForm()
    
    return render(request, 'admin/add_car.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def edit_car(request, car_id):
    """Edit existing car"""
    car = get_object_or_404(Car, id=car_id)
    
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        gallery_files = request.FILES.getlist('gallery_images')
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    car = form.save()
                    
                    # Save new gallery images
                    for img in gallery_files:
                        CarImage.objects.create(car=car, image=img)
                    
                    # Create audit log
                    AuditLog.objects.create(
                        admin_user=request.user,
                        action='UPDATE',
                        target_object='Car',
                        object_id=str(car.id),
                        details=f'Updated car: {car.brand} {car.car_name} ({car.model_year})'
                    )
                    
                    messages.success(request, f'Car "{car.brand} {car.car_name}" updated successfully!')
                    return redirect('manage_cars')
            except Exception as e:
                messages.error(request, f'Error updating car: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CarForm(instance=car)
    
    gallery_images = car.gallery_images.all()
    context = {
        'form': form,
        'car': car,
        'gallery_images': gallery_images,
    }
    return render(request, 'admin/edit_car.html', context)

@login_required
@user_passes_test(is_admin)
def delete_car(request, car_id):
    """Delete car"""
    car = get_object_or_404(Car, id=car_id)
    
    if request.method == 'POST':
        try:
            car_name = f"{car.brand} {car.car_name}"
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='DELETE',
                target_object='Car',
                object_id=str(car.id),
                details=f'Deleted car: {car_name} ({car.model_year})'
            )
            
            car.delete()
            messages.success(request, f'Car "{car_name}" deleted successfully!')
            return redirect('manage_cars')
        except Exception as e:
            messages.error(request, f'Error deleting car: {str(e)}')
            return redirect('manage_cars')
    
    return render(request, 'admin/delete_car.html', {'car': car})

@login_required
@user_passes_test(is_admin)
def delete_car_image(request, image_id):
    """Delete individual car image"""
    image = get_object_or_404(CarImage, id=image_id)
    car_id = image.car.id
    
    if request.method == 'POST':
        try:
            image.delete()
            messages.success(request, 'Image deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting image: {str(e)}')
    
    return redirect('edit_car', car_id=car_id)

@login_required
@user_passes_test(is_admin)
def toggle_car_availability(request, car_id):
    """Toggle car availability status"""
    car = get_object_or_404(Car, id=car_id)
    
    if request.method == 'POST':
        try:
            car.availability_status = not car.availability_status
            car.save()
            
            status = 'available' if car.availability_status else 'unavailable'
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='UPDATE',
                target_object='Car',
                object_id=str(car.id),
                details=f'Marked car as {status}: {car.brand} {car.car_name}'
            )
            
            messages.success(request, f'Car marked as {status}!')
        except Exception as e:
            messages.error(request, f'Error updating car status: {str(e)}')
    
    return redirect('manage_cars')

# ============================================
# ADMIN USER MANAGEMENT - COMPLETE CRUD
# ============================================

@login_required
@user_passes_test(is_admin)
def manage_users(request):
    """Manage users - List all users with filters"""
    users = User.objects.all().order_by('-date_joined')
    
    total_users = users.count()
    active_users = users.filter(is_active=True).count()
    inactive_users = users.filter(is_active=False).count()
    verified_users = users.filter(is_verified=True).count()
    unverified_users = users.filter(is_verified=False).count()
    admin_users = users.filter(is_staff=True).count()
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'inactive':
        users = users.filter(is_active=False)
    elif status == 'verified':
        users = users.filter(is_verified=True)
    elif status == 'unverified':
        users = users.filter(is_verified=False)
    elif status == 'admin':
        users = users.filter(is_staff=True)
    
    # Search
    search = request.GET.get('search')
    if search:
        users = users.filter(
            Q(email__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )
    
    context = {
        'users': users,
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'verified_users': verified_users,
        'unverified_users': unverified_users,
        'admin_users': admin_users,
    }
    return render(request, 'admin/manage_users.html', context)

@login_required
@user_passes_test(is_admin)
def toggle_user_status(request, user_id):
    """Activate/Deactivate user"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        
        # Prevent self-deactivation
        if user == request.user:
            messages.error(request, 'You cannot deactivate your own account!')
            return redirect('manage_users')
        
        try:
            user.is_active = not user.is_active
            user.save()
            
            status = 'activated' if user.is_active else 'deactivated'
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='UPDATE',
                target_object='User',
                object_id=str(user.id),
                details=f'{status.title()} user: {user.email}'
            )
            
            messages.success(request, f'User {user.email} {status} successfully!')
        except Exception as e:
            messages.error(request, f'Error updating user status: {str(e)}')
    
    return redirect('manage_users')

@login_required
@user_passes_test(is_admin)
def toggle_user_verification(request, user_id):
    """Toggle user verification status"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        
        try:
            user.is_verified = not user.is_verified
            user.save()
            
            status = 'verified' if user.is_verified else 'unverified'
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='UPDATE',
                target_object='User',
                object_id=str(user.id),
                details=f'Marked user as {status}: {user.email}'
            )
            
            messages.success(request, f'User {user.email} marked as {status}!')
        except Exception as e:
            messages.error(request, f'Error updating user verification: {str(e)}')
    
    return redirect('manage_users')

@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    """Delete user"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        
        # Prevent self-deletion
        if user == request.user:
            messages.error(request, 'You cannot delete your own account!')
            return redirect('manage_users')
        
        try:
            user_email = user.email
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='DELETE',
                target_object='User',
                object_id=str(user.id),
                details=f'Deleted user: {user_email}'
            )
            
            user.delete()
            messages.success(request, f'User {user_email} deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting user: {str(e)}')
    
    return redirect('manage_users')

@login_required
@user_passes_test(is_admin)
def view_user_details(request, user_id):
    """View detailed user information"""
    user = get_object_or_404(User, id=user_id)
    
    # User statistics
    total_bookings = Booking.objects.filter(user=user).count()
    active_bookings = Booking.objects.filter(user=user, status__in=['PENDING', 'APPROVED']).count()
    completed_bookings = Booking.objects.filter(user=user, status='COMPLETED').count()
    cancelled_bookings = Booking.objects.filter(user=user, status='CANCELLED').count()
    rejected_bookings = Booking.objects.filter(user=user, status='REJECTED').count()
    total_spent = Payment.objects.filter(booking__user=user, status='SUCCESS').aggregate(Sum('amount'))['amount__sum'] or 0
    recent_bookings = Booking.objects.filter(user=user).order_by('-created_at')[:10]
    total_reviews = Review.objects.filter(user=user).count()
    
    context = {
        'profile_user': user,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'rejected_bookings': rejected_bookings,
        'total_spent': total_spent,
        'recent_bookings': recent_bookings,
        'total_reviews': total_reviews,
    }
    return render(request, 'admin/user_details.html', context)

@login_required
@user_passes_test(is_admin)
def make_user_admin(request, user_id):
    """Make a regular user an admin"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        
        try:
            user.is_staff = True
            user.is_superuser = False
            user.save()
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='UPDATE',
                target_object='User',
                object_id=str(user.id),
                details=f'Made user admin: {user.email}'
            )
            
            messages.success(request, f'User {user.email} is now an admin!')
        except Exception as e:
            messages.error(request, f'Error making user admin: {str(e)}')
    
    return redirect('manage_users')

@login_required
@user_passes_test(is_admin)
def remove_admin(request, user_id):
    """Remove admin privileges from a user"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        
        # Prevent self-removal
        if user == request.user:
            messages.error(request, 'You cannot remove admin status from yourself!')
            return redirect('manage_users')
        
        try:
            user.is_staff = False
            user.is_superuser = False
            user.save()
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='UPDATE',
                target_object='User',
                object_id=str(user.id),
                details=f'Removed admin from user: {user.email}'
            )
            
            messages.success(request, f'Admin privileges removed from {user.email}!')
        except Exception as e:
            messages.error(request, f'Error removing admin: {str(e)}')
    
    return redirect('manage_users')

# ============================================
# ADMIN BOOKING MANAGEMENT - COMPLETE CRUD
# ============================================

@login_required
@user_passes_test(is_admin)
def manage_bookings(request):
    """Manage bookings - List all bookings with filters"""
    bookings = Booking.objects.all().order_by('-created_at')
    
    total_bookings = bookings.count()
    pending_bookings = bookings.filter(status='PENDING').count()
    approved_bookings = bookings.filter(status='APPROVED').count()
    completed_bookings = bookings.filter(status='COMPLETED').count()
    cancelled_bookings = bookings.filter(status='CANCELLED').count()
    rejected_bookings = bookings.filter(status='REJECTED').count()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        bookings = bookings.filter(status=status.upper())
    
    # Search
    search = request.GET.get('search')
    if search:
        bookings = bookings.filter(
            Q(booking_id__icontains=search) |
            Q(user__email__icontains=search) |
            Q(user__full_name__icontains=search) |
            Q(car__car_name__icontains=search) |
            Q(car__brand__icontains=search)
        )
    
    context = {
        'bookings': bookings,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'approved_bookings': approved_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'rejected_bookings': rejected_bookings,
    }
    return render(request, 'admin/manage_bookings.html', context)

@login_required
@user_passes_test(is_admin)
def booking_approval(request, booking_id):
    """Approve, reject, complete or cancel booking"""
    booking = get_object_or_404(Booking, booking_id=booking_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        try:
            with transaction.atomic():
                if action == 'approve':
                    booking.status = 'APPROVED'
                    messages.success(request, f'Booking {booking.booking_id} approved successfully!')
                    send_booking_confirmation_email(booking)
                    
                    # Create audit log
                    AuditLog.objects.create(
                        admin_user=request.user,
                        action='APPROVE',
                        target_object='Booking',
                        object_id=booking.booking_id,
                        details=f'Approved booking for {booking.user.full_name}'
                    )
                    
                elif action == 'reject':
                    booking.status = 'REJECTED'
                    messages.warning(request, f'Booking {booking.booking_id} rejected!')
                    
                    # Create audit log
                    AuditLog.objects.create(
                        admin_user=request.user,
                        action='REJECT',
                        target_object='Booking',
                        object_id=booking.booking_id,
                        details=f'Rejected booking for {booking.user.full_name}'
                    )
                
                elif action == 'complete':
                    booking.status = 'COMPLETED'
                    messages.success(request, f'Booking {booking.booking_id} marked as completed!')
                    
                    # Create audit log
                    AuditLog.objects.create(
                        admin_user=request.user,
                        action='UPDATE',
                        target_object='Booking',
                        object_id=booking.booking_id,
                        details=f'Marked booking as completed: {booking.booking_id}'
                    )
                
                elif action == 'cancel':
                    booking.status = 'CANCELLED'
                    if booking.payment_status == 'PAID':
                        booking.payment_status = 'REFUNDED'
                    messages.info(request, f'Booking {booking.booking_id} cancelled!')
                    
                    # Create audit log
                    AuditLog.objects.create(
                        admin_user=request.user,
                        action='CANCEL',
                        target_object='Booking',
                        object_id=booking.booking_id,
                        details=f'Cancelled booking: {booking.booking_id}'
                    )
                
                booking.save()
                
        except Exception as e:
            messages.error(request, f'Error processing booking: {str(e)}')
        
        return redirect('manage_bookings')
    
    return render(request, 'admin/booking_approval.html', {'booking': booking})

@login_required
@user_passes_test(is_admin)
def delete_booking(request, booking_id):
    """Delete booking"""
    if request.method == 'POST':
        booking = get_object_or_404(Booking, booking_id=booking_id)
        
        try:
            booking_id_str = booking.booking_id
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='DELETE',
                target_object='Booking',
                object_id=booking.booking_id,
                details=f'Deleted booking: {booking_id_str}'
            )
            
            booking.delete()
            messages.success(request, f'Booking {booking_id_str} deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting booking: {str(e)}')
    
    return redirect('manage_bookings')

# ============================================
# ADMIN PAYMENT MANAGEMENT - COMPLETE CRUD
# ============================================

@login_required
@user_passes_test(is_admin)
def manage_payments(request):
    """Manage payments - List all payments with filters"""
    payments = Payment.objects.all().order_by('-transaction_date')
    
    total_payments = payments.count()
    successful_payments = payments.filter(status='SUCCESS').count()
    failed_payments = payments.filter(status='FAILED').count()
    pending_payments = payments.filter(status='PENDING').count()
    total_revenue = payments.filter(status='SUCCESS').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Payment method statistics
    upi_payments = payments.filter(payment_method='UPI', status='SUCCESS').count()
    card_payments = payments.filter(payment_method='CARD', status='SUCCESS').count()
    cash_payments = payments.filter(payment_method='CASH', status='SUCCESS').count()
    netbanking_payments = payments.filter(payment_method='NETBANKING', status='SUCCESS').count()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        payments = payments.filter(status=status.upper())
    
    # Filter by method
    method = request.GET.get('method')
    if method:
        payments = payments.filter(payment_method=method.upper())
    
    # Search
    search = request.GET.get('search')
    if search:
        payments = payments.filter(
            Q(payment_id__icontains=search) |
            Q(booking__booking_id__icontains=search) |
            Q(booking__user__email__icontains=search) |
            Q(booking__user__full_name__icontains=search)
        )
    
    context = {
        'payments': payments,
        'total_payments': total_payments,
        'successful_payments': successful_payments,
        'failed_payments': failed_payments,
        'pending_payments': pending_payments,
        'total_revenue': total_revenue,
        'upi_payments': upi_payments,
        'card_payments': card_payments,
        'cash_payments': cash_payments,
        'netbanking_payments': netbanking_payments,
    }
    return render(request, 'admin/manage_payments.html', context)

@login_required
@user_passes_test(is_admin)
def payment_details(request, payment_id):
    """View payment details"""
    payment = get_object_or_404(Payment, payment_id=payment_id)
    return render(request, 'admin/payment_details.html', {'payment': payment})

@login_required
@user_passes_test(is_admin)
def delete_payment(request, payment_id):
    """Delete payment record"""
    if request.method == 'POST':
        payment = get_object_or_404(Payment, payment_id=payment_id)
        
        try:
            payment_id_str = payment.payment_id
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='DELETE',
                target_object='Payment',
                object_id=payment.payment_id,
                details=f'Deleted payment: {payment_id_str}'
            )
            
            payment.delete()
            messages.success(request, f'Payment {payment_id_str} deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting payment: {str(e)}')
    
    return redirect('manage_payments')

# ============================================
# ADMIN REVIEW MANAGEMENT - COMPLETE CRUD
# ============================================

@login_required
@user_passes_test(is_admin)
def manage_reviews(request):
    """Manage reviews - List all reviews with filters"""
    reviews = Review.objects.all().order_by('-date')
    
    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    five_star = reviews.filter(rating=5).count()
    four_star = reviews.filter(rating=4).count()
    three_star = reviews.filter(rating=3).count()
    two_star = reviews.filter(rating=2).count()
    one_star = reviews.filter(rating=1).count()
    
    # Filter by car
    car_id = request.GET.get('car')
    if car_id:
        reviews = reviews.filter(car_id=car_id)
    
    # Filter by user
    user_id = request.GET.get('user')
    if user_id:
        reviews = reviews.filter(user_id=user_id)
    
    # Filter by rating
    rating = request.GET.get('rating')
    if rating:
        reviews = reviews.filter(rating=rating)
    
    # Search
    search = request.GET.get('search')
    if search:
        reviews = reviews.filter(
            Q(comment__icontains=search) |
            Q(user__full_name__icontains=search) |
            Q(car__car_name__icontains=search)
        )
    
    context = {
        'reviews': reviews,
        'total_reviews': total_reviews,
        'avg_rating': round(avg_rating, 1),
        'five_star': five_star,
        'four_star': four_star,
        'three_star': three_star,
        'two_star': two_star,
        'one_star': one_star,
        'cars': Car.objects.all(),
    }
    return render(request, 'admin/manage_reviews.html', context)

@login_required
@user_passes_test(is_admin)
def delete_review(request, review_id):
    """Delete review"""
    if request.method == 'POST':
        review = get_object_or_404(Review, id=review_id)
        
        try:
            review_text = review.comment[:50]
            
            # Create audit log
            AuditLog.objects.create(
                admin_user=request.user,
                action='DELETE',
                target_object='Review',
                object_id=str(review.id),
                details=f'Deleted review: {review_text}...'
            )
            
            review.delete()
            messages.success(request, 'Review deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting review: {str(e)}')
    
    return redirect('manage_reviews')

# ============================================
# ADMIN REPORTS
# ============================================

@login_required
@user_passes_test(is_admin)
def reports(request):
    """Reports page"""
    return render(request, 'admin/reports.html')

@login_required
@user_passes_test(is_admin)
def download_report(request, report_type):
    """Download various reports as CSV"""
    
    # Set filename based on report type
    if report_type == 'daily':
        filename = f'daily_revenue_{date.today().strftime("%Y%m%d")}'
    elif report_type == 'monthly':
        filename = f'monthly_revenue_{date.today().strftime("%Y%m")}'
    elif report_type == 'yearly':
        filename = f'yearly_revenue_{date.today().strftime("%Y")}'
    elif report_type == 'cars':
        filename = 'most_booked_cars'
    elif report_type == 'bookings':
        filename = 'all_bookings'
    elif report_type == 'users':
        filename = 'all_users'
    elif report_type == 'payments':
        filename = 'all_payments'
    elif report_type == 'reviews':
        filename = 'all_reviews'
    else:
        messages.error(request, 'Invalid report type')
        return redirect('reports')
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
    
    writer = csv.writer(response)
    
    # ========== REVENUE REPORTS ==========
    if 'revenue' in report_type:
        writer.writerow(['Date', 'Booking ID', 'Customer', 'Car', 'Amount', 'Payment Method', 'Transaction ID'])
        
        if report_type == 'daily':
            payments = Payment.objects.filter(
                status='SUCCESS',
                transaction_date__date=date.today()
            )
        elif report_type == 'monthly':
            payments = Payment.objects.filter(
                status='SUCCESS',
                transaction_date__year=date.today().year,
                transaction_date__month=date.today().month
            )
        else:
            payments = Payment.objects.filter(
                status='SUCCESS',
                transaction_date__year=date.today().year
            )
        
        for payment in payments:
            writer.writerow([
                payment.transaction_date.strftime('%Y-%m-%d'),
                payment.booking.booking_id,
                payment.booking.user.full_name,
                f"{payment.booking.car.brand} {payment.booking.car.car_name}",
                payment.amount,
                payment.payment_method,
                payment.payment_id
            ])
        
        total = payments.aggregate(Sum('amount'))['amount__sum'] or 0
        writer.writerow([])
        writer.writerow(['Total Revenue:', f'₹ {total}'])
    
    # ========== CAR REPORTS ==========
    elif report_type == 'cars':
        writer.writerow(['Car', 'Brand', 'Category', 'Model Year', 'Price/Day', 'Total Bookings', 'Revenue Generated', 'Avg Rating'])
        
        cars = Car.objects.annotate(
            booking_count=Count('bookings'),
            revenue=Sum('bookings__payment__amount', filter=models.Q(bookings__payment__status='SUCCESS')),
            avg_rating=Avg('reviews__rating')
        ).order_by('-booking_count')
        
        for car in cars:
            writer.writerow([
                car.car_name,
                car.brand,
                car.category,
                car.model_year,
                f'₹ {car.price_per_day}',
                car.booking_count,
                f'₹ {car.revenue or 0}',
                f'{round(car.avg_rating or 0, 1)}/5'
            ])
    
    # ========== BOOKING REPORTS ==========
    elif report_type == 'bookings':
        writer.writerow(['Booking ID', 'Customer', 'Car', 'Pickup Date', 'Drop Date', 'Duration', 'Total Price', 'Status', 'Payment Status', 'Created Date'])
        
        bookings = Booking.objects.all().order_by('-created_at')
        for booking in bookings:
            writer.writerow([
                booking.booking_id,
                booking.user.full_name,
                f"{booking.car.brand} {booking.car.car_name}",
                booking.pickup_date,
                booking.drop_date,
                f'{booking.total_days} days',
                f'₹ {booking.total_price}',
                booking.status,
                booking.payment_status,
                booking.created_at.strftime('%Y-%m-%d')
            ])
    
    # ========== USER REPORTS ==========
    elif report_type == 'users':
        writer.writerow(['Name', 'Email', 'Phone', 'Date Joined', 'Last Login', 'Status', 'Verified', 'Total Bookings', 'Total Spent'])
        
        users = User.objects.all().order_by('-date_joined')
        for user in users:
            total_bookings = Booking.objects.filter(user=user).count()
            total_spent = Payment.objects.filter(
                booking__user=user,
                status='SUCCESS'
            ).aggregate(Sum('amount'))['amount__sum'] or 0
            
            writer.writerow([
                user.full_name,
                user.email,
                user.phone,
                user.date_joined.strftime('%Y-%m-%d'),
                user.last_login.strftime('%Y-%m-%d') if user.last_login else 'Never',
                'Active' if user.is_active else 'Inactive',
                'Verified' if user.is_verified else 'Unverified',
                total_bookings,
                f'₹ {total_spent}'
            ])
    
    # ========== PAYMENT REPORTS ==========
    elif report_type == 'payments':
        writer.writerow(['Payment ID', 'Booking ID', 'Customer', 'Amount', 'Method', 'Status', 'Transaction Date'])
        
        payments = Payment.objects.all().order_by('-transaction_date')
        for payment in payments:
            writer.writerow([
                payment.payment_id,
                payment.booking.booking_id,
                payment.booking.user.full_name,
                f'₹ {payment.amount}',
                payment.payment_method,
                payment.status,
                payment.transaction_date.strftime('%Y-%m-%d %H:%M')
            ])
    
    # ========== REVIEW REPORTS ==========
    elif report_type == 'reviews':
        writer.writerow(['User', 'Car', 'Rating', 'Comment', 'Date'])
        
        reviews = Review.objects.all().order_by('-date')
        for review in reviews:
            writer.writerow([
                review.user.full_name,
                f"{review.car.brand} {review.car.car_name}",
                f'{review.rating}★',
                review.comment,
                review.date.strftime('%Y-%m-%d')
            ])
    
    return response

# ============================================
# ADMIN AUDIT LOGS
# ============================================

@login_required
@user_passes_test(is_admin)
def audit_logs(request):
    """View audit logs"""
    logs = AuditLog.objects.all().order_by('-timestamp')
    
    # Filter by action
    action = request.GET.get('action')
    if action:
        logs = logs.filter(action=action)
    
    # Search
    search = request.GET.get('search')
    if search:
        logs = logs.filter(
            Q(details__icontains=search) |
            Q(target_object__icontains=search) |
            Q(object_id__icontains=search) |
            Q(admin_user__email__icontains=search)
        )
    
    context = {
        'logs': logs[:100],  # Limit to 100 most recent logs
        'total_logs': logs.count(),
        'action_choices': AuditLog.ACTION_CHOICES,
    }
    return render(request, 'admin/audit_logs.html', context)

@login_required
@user_passes_test(is_admin)
def clear_audit_logs(request):
    """Clear all audit logs"""
    if request.method == 'POST':
        try:
            AuditLog.objects.all().delete()
            messages.success(request, 'All audit logs cleared successfully!')
        except Exception as e:
            messages.error(request, f'Error clearing audit logs: {str(e)}')
    
    return redirect('audit_logs')

# ============================================
# ADMIN CONTACT MANAGEMENT
# ============================================

@login_required
@user_passes_test(is_admin)
def manage_contacts(request):
    """Manage contact messages"""
    contacts = Contact.objects.all().order_by('-created_at')
    
    total_contacts = contacts.count()
    resolved_contacts = contacts.filter(is_resolved=True).count()
    unresolved_contacts = contacts.filter(is_resolved=False).count()
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'resolved':
        contacts = contacts.filter(is_resolved=True)
    elif status == 'unresolved':
        contacts = contacts.filter(is_resolved=False)
    
    # Search
    search = request.GET.get('search')
    if search:
        contacts = contacts.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(message__icontains=search)
        )
    
    context = {
        'contacts': contacts,
        'total_contacts': total_contacts,
        'resolved_contacts': resolved_contacts,
        'unresolved_contacts': unresolved_contacts,
    }
    return render(request, 'admin/manage_contacts.html', context)

@login_required
@user_passes_test(is_admin)
def toggle_contact_status(request, contact_id):
    """Toggle contact resolved status"""
    if request.method == 'POST':
        contact = get_object_or_404(Contact, id=contact_id)
        
        try:
            contact.is_resolved = not contact.is_resolved
            contact.save()
            
            status = 'resolved' if contact.is_resolved else 'unresolved'
            messages.success(request, f'Contact marked as {status}!')
        except Exception as e:
            messages.error(request, f'Error updating contact: {str(e)}')
    
    return redirect('manage_contacts')

@login_required
@user_passes_test(is_admin)
def delete_contact(request, contact_id):
    """Delete contact message"""
    if request.method == 'POST':
        contact = get_object_or_404(Contact, id=contact_id)
        
        try:
            contact.delete()
            messages.success(request, 'Contact message deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting contact: {str(e)}')
    
    return redirect('manage_contacts')
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard with complete statistics and charts"""
    
    # ========== CAR STATISTICS ==========
    total_cars = Car.objects.count()
    available_cars = Car.objects.filter(availability_status=True).count()
    booked_cars = Car.objects.filter(availability_status=False).count()
    
    # ========== USER STATISTICS ==========
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()
    verified_users = User.objects.filter(is_verified=True).count()
    unverified_users = User.objects.filter(is_verified=False).count()
    admin_users = User.objects.filter(is_staff=True).count()
    
    # ========== BOOKING STATISTICS ==========
    total_bookings = Booking.objects.count()
    pending_bookings = Booking.objects.filter(status='PENDING').count()
    approved_bookings = Booking.objects.filter(status='APPROVED').count()
    completed_bookings = Booking.objects.filter(status='COMPLETED').count()
    cancelled_bookings = Booking.objects.filter(status='CANCELLED').count()
    rejected_bookings = Booking.objects.filter(status='REJECTED').count()
    
    # ========== PAYMENT STATISTICS ==========
    total_payments = Payment.objects.count()
    successful_payments = Payment.objects.filter(status='SUCCESS').count()
    failed_payments = Payment.objects.filter(status='FAILED').count()
    pending_payments = Payment.objects.filter(status='PENDING').count()
    total_revenue = Payment.objects.filter(status='SUCCESS').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # ========== REVIEW STATISTICS ==========
    total_reviews = Review.objects.count()
    avg_rating = Review.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    five_star_reviews = Review.objects.filter(rating=5).count()
    four_star_reviews = Review.objects.filter(rating=4).count()
    three_star_reviews = Review.objects.filter(rating=3).count()
    two_star_reviews = Review.objects.filter(rating=2).count()
    one_star_reviews = Review.objects.filter(rating=1).count()
    
    # ========== CHART DATA - MONTHLY REVENUE ==========
    monthly_revenue = []
    months = []
    today = date.today()
    
    for i in range(5, -1, -1):
        month_date = today - timedelta(days=30*i)
        month_str = month_date.strftime('%b %Y')
        months.append(month_str)
        
        year = month_date.year
        month = month_date.month
        
        month_revenue = Payment.objects.filter(
            status='SUCCESS',
            transaction_date__year=year,
            transaction_date__month=month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        monthly_revenue.append(float(month_revenue))
    
    # ========== CHART DATA - MOST BOOKED CARS ==========
    most_booked_cars = Car.objects.annotate(
        booking_count=Count('bookings')
    ).order_by('-booking_count')[:5]
    
    most_booked_labels = []
    most_booked_data = []
    for car in most_booked_cars:
        most_booked_labels.append(f"{car.brand} {car.car_name}")
        most_booked_data.append(car.booking_count)
    
    # ========== CHART DATA - BOOKING STATUS ==========
    booking_status_data = {
        'labels': ['Pending', 'Approved', 'Completed', 'Cancelled', 'Rejected'],
        'data': [
            pending_bookings,
            approved_bookings,
            completed_bookings,
            cancelled_bookings,
            rejected_bookings,
        ]
    }
    
    # ========== CHART DATA - CAR CATEGORY DISTRIBUTION ==========
    category_labels = []
    category_data = []
    for category_key, category_value in Car.CATEGORY_CHOICES:
        count = Car.objects.filter(category=category_key).count()
        if count > 0:
            category_labels.append(category_value)
            category_data.append(count)
    
    # ========== RECENT ACTIVITIES ==========
    recent_bookings = Booking.objects.all().order_by('-created_at')[:5]
    recent_users = User.objects.all().order_by('-date_joined')[:5]
    
    # ========== DEBUG PRINT - CHECK DATA ==========
    print("\n" + "="*50)
    print("ADMIN DASHBOARD DATA DEBUG")
    print("="*50)
    print(f"Months: {months}")
    print(f"Monthly Revenue: {monthly_revenue}")
    print(f"Most Booked Labels: {most_booked_labels}")
    print(f"Most Booked Data: {most_booked_data}")
    print(f"Booking Status Data: {booking_status_data}")
    print(f"Category Labels: {category_labels}")
    print(f"Category Data: {category_data}")
    print("="*50 + "\n")
    
    # ========== CONTEXT ==========
    context = {
        # Car Statistics
        'total_cars': total_cars,
        'available_cars': available_cars,
        'booked_cars': booked_cars,
        
        # User Statistics
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'verified_users': verified_users,
        'unverified_users': unverified_users,
        'admin_users': admin_users,
        
        # Booking Statistics
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'approved_bookings': approved_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'rejected_bookings': rejected_bookings,
        
        # Payment Statistics
        'total_payments': total_payments,
        'successful_payments': successful_payments,
        'failed_payments': failed_payments,
        'pending_payments': pending_payments,
        'total_revenue': total_revenue,
        
        # Review Statistics
        'total_reviews': total_reviews,
        'avg_rating': round(avg_rating, 1),
        'five_star_reviews': five_star_reviews,
        'four_star_reviews': four_star_reviews,
        'three_star_reviews': three_star_reviews,
        'two_star_reviews': two_star_reviews,
        'one_star_reviews': one_star_reviews,
        
        # Chart Data - CONVERT TO JSON
        'months': json.dumps(months),
        'monthly_revenue': json.dumps(monthly_revenue),
        'most_booked_labels': json.dumps(most_booked_labels),
        'most_booked_data': json.dumps(most_booked_data),
        'booking_status_data': json.dumps(booking_status_data),
        'category_labels': json.dumps(category_labels),
        'category_data': json.dumps(category_data),
        
        # Recent Activities
        'recent_bookings': recent_bookings,
        'recent_users': recent_users,
    }
    
    return render(request, 'admin/admin_dashboard.html', context)



@login_required
def dashboard(request):
    """User dashboard with statistics and charts"""
    user = request.user
    
    # Get user statistics
    total_bookings = Booking.objects.filter(user=user).count()
    active_bookings = Booking.objects.filter(
        user=user, 
        status__in=['PENDING', 'APPROVED']
    ).count()
    completed_bookings = Booking.objects.filter(user=user, status='COMPLETED').count()
    cancelled_bookings = Booking.objects.filter(user=user, status='CANCELLED').count()
    rejected_bookings = Booking.objects.filter(user=user, status='REJECTED').count()
    
    total_spent = Payment.objects.filter(
        booking__user=user, 
        status='SUCCESS'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Get recent bookings
    recent_bookings = Booking.objects.filter(user=user).order_by('-created_at')[:5]
    
    # Prepare chart data for booking status
    booking_status_data = {
        'labels': ['Pending', 'Approved', 'Completed', 'Cancelled', 'Rejected'],
        'data': [
            Booking.objects.filter(user=user, status='PENDING').count(),
            Booking.objects.filter(user=user, status='APPROVED').count(),
            Booking.objects.filter(user=user, status='COMPLETED').count(),
            Booking.objects.filter(user=user, status='CANCELLED').count(),
            Booking.objects.filter(user=user, status='REJECTED').count(),
        ]
    }
    
    # Monthly spending data - Last 6 months
    monthly_spending = []
    months = []
    today = date.today()
    
    for i in range(5, -1, -1):
        month_date = today - timedelta(days=30*i)
        month_str = month_date.strftime('%b %Y')
        months.append(month_str)
        
        year = month_date.year
        month = month_date.month
        
        month_spent = Payment.objects.filter(
            booking__user=user,
            status='SUCCESS',
            transaction_date__year=year,
            transaction_date__month=month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        monthly_spending.append(float(month_spent))
    
    # Debug print
    print("\n" + "="*50)
    print(f"USER DASHBOARD DATA - {user.email}")
    print("="*50)
    print(f"Booking Status Data: {booking_status_data}")
    print(f"Months: {months}")
    print(f"Monthly Spending: {monthly_spending}")
    print("="*50 + "\n")
    
    context = {
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'rejected_bookings': rejected_bookings,
        'total_spent': total_spent,
        'recent_bookings': recent_bookings,
        'booking_status_data': json.dumps(booking_status_data),
        'months': json.dumps(months),
        'monthly_spending': json.dumps(monthly_spending),
    }
    return render(request, 'user/dashboard.html', context)