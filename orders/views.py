
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Cart, CartItem
from products.models import Product

from django.db import transaction
from decimal import Decimal

from .models import Cart, CartItem, Order, VendorOrder, OrderItem
from .forms import CheckoutForm


def customer_required(user):
    return user.is_authenticated and user.role == 'CUSTOMER'


@login_required
def add_to_cart(request, product_id):

    if not customer_required(request.user):
        messages.error(request, "Only customers can use the shopping cart.")
        return redirect('catalog')

    if request.method != 'POST':
        return redirect('catalog')

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True,
        vendor__status='APPROVED'
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 0

    if quantity < 1:
        messages.error(request, "Please enter a valid quantity.")

    elif product.stock < quantity:
        messages.error(request, "Not enough stock available.")

    else:
        cart, created = Cart.objects.get_or_create(
            customer=request.user
        )

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            new_quantity = item.quantity + quantity

            if new_quantity > product.stock:
                messages.error(request, "Not enough stock available.")
            else:
                item.quantity = new_quantity
                item.save()
                messages.success(request, "Cart updated successfully!")
        else:
            messages.success(request, "Product added to cart!")

    return redirect('cart')


@login_required
def view_cart(request):

    if not customer_required(request.user):
        return redirect('catalog')

    cart, created = Cart.objects.get_or_create(
        customer=request.user
    )

    items = cart.items.select_related('product')

    total = sum(
        item.subtotal() for item in items
    )

    return render(
        request,
        'orders/cart.html',
        {
            'cart': cart,
            'items': items,
            'total': total
        }
    )


@login_required
def update_cart(request, item_id):

    if not customer_required(request.user):
        return redirect('catalog')

    if request.method == 'POST':
        cart, created = Cart.objects.get_or_create(
            customer=request.user
        )

        item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (TypeError, ValueError):
            quantity = 0

        if quantity < 1:
            messages.error(request, "Quantity must be at least 1.")

        elif quantity > item.product.stock:
            messages.error(request, "Not enough stock available.")

        else:
            item.quantity = quantity
            item.save()
            messages.success(request, "Cart updated!")

    return redirect('cart')


@login_required
def remove_from_cart(request, item_id):

    if not customer_required(request.user):
        return redirect('catalog')

    if request.method == 'POST':
        cart, created = Cart.objects.get_or_create(
            customer=request.user
        )

        item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        item.delete()
        messages.success(request, "Product removed from cart.")

    return redirect('cart')



@login_required
def checkout(request):

    if request.user.role != 'CUSTOMER':
        messages.error(request, "Only customers can place orders.")
        return redirect('catalog')

    cart, created = Cart.objects.get_or_create(
        customer=request.user
    )

    cart_items = list(
        cart.items.select_related('product', 'product__vendor')
    )

    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    total = sum(
        (item.product.price * item.quantity for item in cart_items),
        Decimal('0.00')
    )

    if request.method == 'POST':

        form = CheckoutForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                for item in cart_items:

                    product = item.product

                    if not product.is_active:
                        messages.error(
                            request,
                            f"{product.name} is no longer available."
                        )
                        return redirect('cart')

                    if product.vendor.status != 'APPROVED':
                        messages.error(
                            request,
                            f"{product.name} vendor is not approved."
                        )
                        return redirect('cart')

                    if item.quantity > product.stock:
                        messages.error(
                            request,
                            f"Insufficient stock for {product.name}."
                        )
                        return redirect('cart')

                order = form.save(commit=False)

                order.customer = request.user
                order.total_amount = total
                order.payment_status = Order.PaymentStatus.PENDING
                order.status = Order.Status.PENDING

                order.save()

                vendor_groups = {}

                for item in cart_items:
                    vendor_id = item.product.vendor_id

                    if vendor_id not in vendor_groups:
                        vendor_groups[vendor_id] = []

                    vendor_groups[vendor_id].append(item)

                for vendor_id, items in vendor_groups.items():

                    vendor_subtotal = sum(
                        (
                            item.product.price * item.quantity
                            for item in items
                        ),
                        Decimal('0.00')
                    )

                    vendor_order = VendorOrder.objects.create(
                        order=order,
                        vendor_id=vendor_id,
                        subtotal=vendor_subtotal
                    )

                    for item in items:

                        product = item.product

                        OrderItem.objects.create(
                            vendor_order=vendor_order,
                            product=product,
                            product_name=product.name,
                            quantity=item.quantity,
                            unit_price=product.price
                        )

                        product.stock -= item.quantity
                        product.save(update_fields=['stock'])

                cart.items.all().delete()

            messages.success(
                request,
                f"Order #{order.id} placed successfully!"
            )

            if order.payment_method == Order.PaymentMethod.ONLINE:
                return redirect('demo_payment', order_id=order.id)

            return redirect('customer_orders')

    else:
        form = CheckoutForm()

    return render(
        request,
        'orders/checkout.html',
        {
            'form': form,
            'cart_items': cart_items,
            'total': total
        }
    )



@login_required
def customer_orders(request):

    if request.user.role != 'CUSTOMER':
        messages.error(request, "Access denied.")
        return redirect('catalog')

    orders = Order.objects.filter(
        customer=request.user
    ).order_by('-created_at')

    return render(
        request,
        'orders/customer_orders.html',
        {'orders': orders}
    )


@login_required
def customer_order_detail(request, order_id):

    if request.user.role != 'CUSTOMER':
        messages.error(request, "Access denied.")
        return redirect('catalog')

    order = get_object_or_404(
        Order.objects.prefetch_related(
            'vendor_orders__vendor',
            'vendor_orders__items'
        ),
        id=order_id,
        customer=request.user
    )

    return render(
        request,
        'orders/order_detail.html',
        {'order': order}
    )


@login_required
def vendor_orders(request):

    if request.user.role != 'VENDOR':
        messages.error(request, "Access denied.")
        return redirect('catalog')

    if not hasattr(request.user, 'vendor_profile'):
        messages.error(request, "Vendor profile not found.")
        return redirect('catalog')

    vendor = request.user.vendor_profile

    if vendor.status != 'APPROVED':
        messages.error(request, "Your vendor account is not approved.")
        return redirect('catalog')

    orders = VendorOrder.objects.filter(
        vendor=vendor
    ).select_related(
        'order',
        'order__customer'
    ).prefetch_related(
        'items'
    ).order_by('-order__created_at')

    return render(
        request,
        'orders/vendor_orders.html',
        {'orders': orders}
    )



@login_required
def update_vendor_order(request, order_id):

    if request.user.role != 'VENDOR':
        return redirect('catalog')

    if not hasattr(request.user, 'vendor_profile'):
        return redirect('catalog')

    vendor = request.user.vendor_profile

    if vendor.status != 'APPROVED':
        messages.error(request, "Your vendor account is not approved.")
        return redirect('catalog')

    if request.method == 'POST':

        vendor_order = get_object_or_404(
            VendorOrder,
            id=order_id,
            vendor=vendor
        )

        new_status = request.POST.get('status')

        allowed_statuses = [
            Order.Status.PROCESSING,
            Order.Status.SHIPPED,
            Order.Status.DELIVERED,
        ]

        if new_status in allowed_statuses:

            # Update vendor order
            vendor_order.status = new_status
            vendor_order.save(update_fields=['status'])

            # Get all vendor order statuses for this main order
            vendor_statuses = list(
                VendorOrder.objects.filter(
                    order=vendor_order.order
                ).values_list('status', flat=True)
            )

            # Synchronize the main customer order status
            if all(status == Order.Status.DELIVERED for status in vendor_statuses):
                main_status = Order.Status.DELIVERED

            elif all(
                status in [Order.Status.SHIPPED, Order.Status.DELIVERED]
                for status in vendor_statuses
            ):
                main_status = Order.Status.SHIPPED

            elif any(
                status in [
                    Order.Status.PROCESSING,
                    Order.Status.SHIPPED,
                    Order.Status.DELIVERED
                ]
                for status in vendor_statuses
            ):
                main_status = Order.Status.PROCESSING

            else:
                main_status = Order.Status.PENDING

            vendor_order.order.status = main_status
            vendor_order.order.save(update_fields=['status'])

            messages.success(
                request,
                f"Order #{vendor_order.id} status updated successfully."
            )

        else:
            messages.error(request, "Invalid order status.")

    return redirect('vendor_orders')



@login_required
def demo_payment(request, order_id):

    if request.user.role != 'CUSTOMER':
        return redirect('catalog')

    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user
    )

    if order.payment_method != Order.PaymentMethod.ONLINE:
        messages.error(request, "This order does not require online payment.")
        return redirect('customer_orders')

    if order.payment_status == Order.PaymentStatus.PAID:
        messages.info(request, "This order has already been paid.")
        return redirect('customer_order_detail', order_id=order.id)

    if request.method == 'POST':

        order.payment_status = Order.PaymentStatus.PAID
        order.save(update_fields=['payment_status'])

        messages.success(
            request,
            "Demo payment successful! No real money was transferred."
        )

        return redirect('customer_order_detail', order_id=order.id)

    return render(
        request,
        'orders/demo_payment.html',
        {'order': order}
    )

