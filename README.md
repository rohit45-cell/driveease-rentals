# 🚗 DriveEase Rentals - Premium Car Rental Management System

![DriveEase Rentals](https://img.shields.io/badge/DriveEase-Rentals-0A2472?style=for-the-badge&logo=car&logoColor=F4B942)
![Django](https://img.shields.io/badge/Django-4.2.7-092E20?style=for-the-badge&logo=django)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

<div align="center">
  <img src="rentalapp/static/img/f2.png" alt="DriveEase Rentals Logo" width="200">
  <h3>Drive Your Journey with Confidence</h3>
  <p><strong>Founded by Ganesh M • Est. 2026</strong></p>
</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [✨ Features](#-features)
- [🛠️ Technology Stack](#️-technology-stack)
- [📁 Project Structure](#-project-structure)
- [🚀 Installation Guide](#-installation-guide)
- [⚙️ Configuration](#️-configuration)
- [📊 Database Setup](#-database-setup)
- [👥 User Roles](#-user-roles)
- [🎯 Usage Guide](#-usage-guide)
- [📱 Screenshots](#-screenshots)
- [🔒 Security Features](#-security-features)
- [🧪 Testing](#-testing)
- [🌐 Deployment](#-deployment)
- [👨‍💻 Developer](#-developer)
- [📄 License](#-license)

---

## 📌 Overview

**DriveEase Rentals** is a **production-ready, full-featured Car Rental Management System** built with Django. It provides a seamless platform for users to browse, book, and manage premium car rentals, while giving administrators complete control over the entire fleet, bookings, users, and payments.

Founded in **2026 by Ganesh M**, DriveEase aims to revolutionize the car rental industry through technology, transparency, and exceptional customer experience.

### 🎯 Key Objectives

- ✅ Provide a seamless car booking experience
- ✅ Complete admin control over all operations
- ✅ Real-time analytics and reporting
- ✅ Secure and scalable architecture
- ✅ Premium UI/UX with dark mode
- ✅ Portfolio-ready project

---

## ✨ Features

### 👤 **User Features**
| Feature | Description |
|---------|-------------|
| 🔐 **Authentication** | Custom user model with email login, phone validation, profile upload |
| 🚘 **Car Browsing** | Advanced filters (category, price, transmission, fuel type) |
| 📅 **Booking System** | Date selection, auto price calculation, double booking prevention |
| 💳 **Payment Simulation** | Multiple payment methods (UPI, Card, Cash, NetBanking) |
| 📄 **Invoice Generation** | PDF invoice download with ReportLab |
| ⭐ **Reviews & Ratings** | Rate and review completed rentals |
| 📊 **Dashboard** | Booking statistics, spending charts, recent activity |
| 👤 **Profile Management** | Edit profile, change password, upload license |
| ❌ **Cancellation** | Easy cancellation with refund simulation |

### 👑 **Admin Features**
| Feature | Description |
|---------|-------------|
| 🚗 **Car Management** | Complete CRUD operations with image gallery |
| 👥 **User Management** | Activate/deactivate, verify users, make admin, delete users |
| 📅 **Booking Management** | Approve, reject, complete, cancel bookings |
| 💰 **Payment Management** | View all transactions, payment details, delete records |
| ⭐ **Review Management** | Monitor and delete inappropriate reviews |
| 📊 **Advanced Analytics** | 6+ dynamic charts with real-time data |
| 📈 **Reports** | CSV downloads (revenue, cars, bookings, users, payments, reviews) |
| 📋 **Audit Logs** | Complete admin action tracking |
| 📞 **Contact Management** | Handle customer inquiries |

### 📊 **Dashboard Analytics**
| Chart Type | Description |
|-----------|-------------|
| 📈 **Monthly Revenue** | 6-month revenue trend line chart |
| 🚘 **Most Booked Cars** | Top 5 cars bar chart |
| 🥧 **Booking Status** | Distribution pie chart |
| 🍩 **Car Categories** | Category doughnut chart |
| 💰 **User Spending** | Monthly spending line chart |
| 📊 **Booking Status (User)** | Personal booking distribution |

### 🎨 **UI/UX Features**
- ✅ **Premium Luxury Theme** - Deep blue & gold color scheme
- ✅ **Dark Mode** - Toggle with localStorage persistence
- ✅ **Fully Responsive** - Mobile, tablet, desktop optimized
- ✅ **Smooth Animations** - Hover effects, transitions, counters
- ✅ **Professional Footer** - Multi-column with developer branding
- ✅ **Custom Logo** - Brand identity with f2.png

### 🔒 **Security Features**
- ✅ CSRF Protection
- ✅ SQL Injection Prevention
- ✅ XSS Protection
- ✅ Password Hashing
- ✅ Session Management (1 hour timeout)
- ✅ Role-Based Access Control
- ✅ Atomic Transactions

---

## 🛠️ Technology Stack

### **Backend**
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Core programming language |
| Django | 4.2.7 | Web framework |
| SQLite | 3.x | Development database |
| PostgreSQL | 14.x | Production database (optional) |
| ReportLab | 4.0.9 | PDF invoice generation |

### **Frontend**
| Technology | Version | Purpose |
|------------|---------|---------|
| HTML5 | - | Structure |
| CSS3 | - | Styling |
| Bootstrap | 5.3 | Responsive framework |
| JavaScript | ES6 | Interactivity |
| Chart.js | 4.4.0 | Data visualization |
| Font Awesome | 6.4.0 | Icons |
| Google Fonts | - | Inter font family |

### **Development Tools**
| Tool | Purpose |
|------|---------|
| Git | Version control |
| Virtualenv | Environment isolation |
| VS Code | IDE |
| Django Debug Toolbar | Debugging |

---

## 📁 Project Structure
driveease/
├── manage.py
├── driveease/
│ ├── init.py
│ ├── settings.py
│ ├── urls.py
│ └── wsgi.py
├── rentalapp/
│ ├── init.py
│ ├── admin.py
│ ├── apps.py
│ ├── forms.py
│ ├── models.py
│ ├── urls.py
│ ├── views.py
│ ├── signals.py
│ ├── utils.py
│ ├── middleware.py
│ ├── context_processors.py
│ ├── decorators.py
│ ├── validators.py
│ ├── templates/
│ │ ├── base.html
│ │ ├── home.html
│ │ ├── about.html
│ │ ├── cars.html
│ │ ├── car_detail.html
│ │ ├── pricing.html
│ │ ├── contact.html
│ │ ├── terms.html
│ │ ├── privacy.html
│ │ ├── 404.html
│ │ ├── 500.html
│ │ ├── signup.html
│ │ ├── login.html
│ │ ├── password_change.html
│ │ ├── password_reset.html
│ │ ├── password_reset_done.html
│ │ ├── password_reset_confirm.html
│ │ ├── password_reset_complete.html
│ │ ├── emails/
│ │ │ ├── booking_confirmation.html
│ │ │ ├── payment_confirmation.html
│ │ │ └── booking_status_update.html
│ │ ├── user/
│ │ │ ├── dashboard.html
│ │ │ ├── profile.html
│ │ │ ├── edit_profile.html
│ │ │ ├── booking_history.html
│ │ │ ├── booking_detail.html
│ │ │ ├── cancel_booking.html
│ │ │ ├── review_form.html
│ │ │ ├── book_car.html
│ │ │ └── make_payment.html
│ │ └── admin/
│ │ ├── admin_dashboard.html
│ │ ├── manage_cars.html
│ │ ├── add_car.html
│ │ ├── edit_car.html
│ │ ├── delete_car.html
│ │ ├── manage_bookings.html
│ │ ├── booking_approval.html
│ │ ├── manage_users.html
│ │ ├── user_details.html
│ │ ├── manage_payments.html
│ │ ├── payment_details.html
│ │ ├── manage_reviews.html
│ │ ├── reports.html
│ │ ├── audit_logs.html
│ │ └── manage_contacts.html
│ └── static/
│ ├── css/
│ │ └── style.css
│ ├── js/
│ │ └── main.js
│ └── img/
│ ├── f2.png (logo)
│ └── ganesh-m.jpg (founder)
└── media/ (user uploads)
├── cars/
└── profiles/

text

**Total Templates: 40+** (Exceeds requirement)

---

## 🚀 Installation Guide

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Virtualenv (recommended)
- Git (optional)

### Step-by-Step Installation

#### 1️⃣ Clone the Repository

```bash
git clone https://github.com/rohit45-cell/driveease-rentals.git
cd driveease-rentals
2️⃣ Create Virtual Environment
Windows:

bash
python -m venv env
env\Scripts\activate
macOS/Linux:

bash
python3 -m venv env
source env/bin/activate
3️⃣ Install Dependencies
bash
pip install -r requirements.txt