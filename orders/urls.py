
from django.urls import path
from . import views

urlpatterns = [
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('', views.view_cart, name='cart'),
    path('update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),

    # Customer order history
    path('my-orders/', views.customer_orders, name='customer_orders'),
    path('my-orders/<int:order_id>/', views.customer_order_detail, name='customer_order_detail'),

    path('vendor-orders/', views.vendor_orders, name='vendor_orders'),

path('vendor-orders/update/<int:order_id>/',
     views.update_vendor_order,
     name='update_vendor_order'),

     path(
    'payment/<int:order_id>/',
    views.demo_payment,
    name='demo_payment'
),
]
