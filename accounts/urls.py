
from django.urls import path
from . import views

urlpatterns = [
    path('vendor-login/', views.vendor_login, name='vendor_login'),
    path('vendor-logout/', views.vendor_logout, name='vendor_logout'),

    path('register/', views.customer_register, name='customer_register'),
    path('login/', views.customer_login, name='customer_login'),
    path('logout/', views.customer_logout, name='customer_logout'),
]
