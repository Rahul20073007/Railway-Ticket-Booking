from django.urls import path
from . import views

urlpatterns = [
    # Auth Endpoints
    path('', views.login, name='login'), 
    path('register/', views.userregister, name='register'),
    path('logout/', views.logout, name='logout'),
    
    # Dashboard & Booking Endpoints
    path('home/', views.home, name='home'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
]