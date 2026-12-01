
from django.contrib import admin
from .models import Cart, CartItem, Order, VendorOrder, OrderItem


# Cart Management
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'created_at')
    search_fields = ('customer__username',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity')


# Display vendor orders inside the main order
class VendorOrderInline(admin.TabularInline):
    model = VendorOrder
    extra = 0
    show_change_link = True
    fields = ('vendor', 'subtotal', 'status')
    readonly_fields = ('vendor', 'subtotal')


# Main Order Management
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer',
        'full_name',
        'total_amount',
        'payment_method',
        'payment_status',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'payment_method',
        'payment_status',
        'created_at',
    )

    search_fields = (
        'customer__username',
        'full_name',
        'phone',
    )

    ordering = ('-created_at',)

    inlines = [VendorOrderInline]


# Display purchased products inside each vendor order
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product_name', 'quantity', 'unit_price')
    readonly_fields = ('product_name', 'quantity', 'unit_price')


# Vendor Order Management
@admin.register(VendorOrder)
class VendorOrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'order',
        'vendor',
        'subtotal',
        'status',
    )

    list_filter = ('status', 'vendor')

    search_fields = (
        'vendor__business_name',
        'order__full_name',
    )

    inlines = [OrderItemInline]


# Order Item Management
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product_name',
        'quantity',
        'unit_price',
        'vendor_order',
    )
