/**
 * DriveEase Rentals - Main JavaScript
 * Developer: Ganesh-45
 * Copyright © 2026
 */

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    'use strict';
    
    // Initialize all components
    initializeNavbar();
    initializeTooltips();
    initializeFormValidation();
    initializeDatePickers();
    initializePriceCalculators();
    initializeCarFilters();
    initializeNotifications();
});

/**
 * Navbar scroll effect
 */
function initializeNavbar() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;
    
    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            navbar.classList.add('navbar-scrolled');
        } else {
            navbar.classList.remove('navbar-scrolled');
        }
    });
}

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Form validation
 */
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

/**
 * Initialize date pickers with min date constraints
 */
function initializeDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    dateInputs.forEach(input => {
        if (!input.min) {
            input.min = today;
        }
        
        // Handle pickup/drop date logic
        if (input.name === 'pickup_date') {
            input.addEventListener('change', function() {
                const dropDate = document.querySelector('input[name="drop_date"]');
                if (dropDate) {
                    dropDate.min = this.value;
                    if (dropDate.value && dropDate.value < this.value) {
                        dropDate.value = this.value;
                    }
                }
                calculateTotalDays();
            });
        }
        
        if (input.name === 'drop_date') {
            input.addEventListener('change', calculateTotalDays);
        }
    });
}

/**
 * Calculate total days and price for booking
 */
function calculateTotalDays() {
    const pickupDate = document.querySelector('input[name="pickup_date"]');
    const dropDate = document.querySelector('input[name="drop_date"]');
    const pricePerDay = document.querySelector('input[name="price_per_day"]');
    const totalDaysSpan = document.getElementById('total-days');
    const totalPriceSpan = document.getElementById('total-price');
    const priceCalc = document.getElementById('price-calculation');
    
    if (pickupDate && dropDate && pickupDate.value && dropDate.value) {
        const pickup = new Date(pickupDate.value);
        const drop = new Date(dropDate.value);
        const diffTime = Math.abs(drop - pickup);
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        
        if (diffDays > 0 && pricePerDay) {
            totalDaysSpan.textContent = diffDays;
            const total = diffDays * parseFloat(pricePerDay.value);
            totalPriceSpan.textContent = '₹ ' + total.toLocaleString('en-IN');
            priceCalc.style.display = 'block';
        }
    }
}

/**
 * Car filtering
 */
function initializeCarFilters() {
    const filterForm = document.getElementById('car-filter-form');
    if (!filterForm) return;
    
    // Auto-submit on filter change
    const filterInputs = filterForm.querySelectorAll('select, input');
    filterInputs.forEach(input => {
        input.addEventListener('change', function() {
            filterForm.submit();
        });
    });
    
    // Price range slider
    const priceRange = document.getElementById('price-range');
    const priceValue = document.getElementById('price-value');
    
    if (priceRange && priceValue) {
        priceValue.textContent = '₹ ' + priceRange.value;
        
        priceRange.addEventListener('input', function() {
            priceValue.textContent = '₹ ' + this.value;
        });
    }
}

/**
 * Show notifications
 */
function showNotification(message, type = 'success') {
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show animate-fade-in-up`;
    alert.innerHTML = `
        <i class="fas ${icons[type]} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container.mt-5.pt-4');
    if (container) {
        container.insertBefore(alert, container.firstChild);
        
        // Auto dismiss after 5 seconds
        setTimeout(() => {
            alert.remove();
        }, 5000);
    }
}

/**
 * Initialize notifications
 */
function initializeNotifications() {
    // Check for Django messages and convert to notifications
    const messages = document.querySelectorAll('.alert');
    messages.forEach(message => {
        setTimeout(() => {
            message.remove();
        }, 5000);
    });
}

/**
 * AJAX request helper
 */
async function ajaxRequest(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken')
        }
    };
    
    if (data) {
        options.headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('AJAX Error:', error);
        showNotification('An error occurred. Please try again.', 'error');
        throw error;
    }
}

/**
 * Get CSRF token from cookies
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Lazy load images
 */
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    const lazyImages = document.querySelectorAll('img.lazy');
    lazyImages.forEach(img => imageObserver.observe(img));
}

/**
 * Export functionality
 */
function exportToCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

function convertToCSV(objArray) {
    const array = typeof objArray !== 'object' ? JSON.parse(objArray) : objArray;
    let str = '';
    
    for (let i = 0; i < array.length; i++) {
        let line = '';
        for (let index in array[i]) {
            if (line !== '') line += ',';
            line += array[i][index];
        }
        str += line + '\r\n';
    }
    return str;
}

/**
 * Print invoice
 */
function printInvoice(bookingId) {
    const printWindow = window.open(`/download-invoice/${bookingId}/`, '_blank');
    printWindow.onload = function() {
        printWindow.print();
    };
}

/**
 * Initialize carousel
 */
function initializeCarousel() {
    const carousels = document.querySelectorAll('.carousel');
    carousels.forEach(carousel => {
        new bootstrap.Carousel(carousel, {
            interval: 5000,
            wrap: true
        });
    });
}

/**
 * Handle payment method selection
 */
function initializePaymentMethods() {
    const paymentRadios = document.querySelectorAll('input[name="payment_method"]');
    const upiDetails = document.getElementById('upi-details');
    const cardDetails = document.getElementById('card-details');
    
    paymentRadios.forEach(radio => {
        radio.addEventListener('change', function() {
            if (this.value === 'UPI' && upiDetails) {
                upiDetails.style.display = 'block';
                if (cardDetails) cardDetails.style.display = 'none';
            } else if (this.value === 'CARD' && cardDetails) {
                cardDetails.style.display = 'block';
                if (upiDetails) upiDetails.style.display = 'none';
            } else {
                if (upiDetails) upiDetails.style.display = 'none';
                if (cardDetails) cardDetails.style.display = 'none';
            }
        });
    });
}

// Initialize all components when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    initializeCarousel();
    initializePaymentMethods();
});