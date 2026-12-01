
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from .models import Category

from .models import Product
from .forms import ProductForm


def approved_vendor_required(user):
    if not user.is_authenticated or user.role != 'VENDOR':
        return False

    return (
        hasattr(user, 'vendor_profile')
        and user.vendor_profile.status == 'APPROVED'
    )


@login_required
def vendor_products(request):
    if not approved_vendor_required(request.user):
        raise PermissionDenied

    products = Product.objects.filter(
        vendor=request.user.vendor_profile
    )

    return render(
        request,
        'products/vendor_products.html',
        {'products': products}
    )


@login_required
def add_product(request):
    if not approved_vendor_required(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user.vendor_profile
            product.save()

            messages.success(request, 'Product added successfully!')
            return redirect('vendor_products')

    else:
        form = ProductForm()

    return render(request, 'products/product_form.html', {'form': form})


@login_required
def edit_product(request, pk):
    if not approved_vendor_required(request.user):
        raise PermissionDenied

    product = get_object_or_404(
        Product,
        pk=pk,
        vendor=request.user.vendor_profile
    )

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('vendor_products')

    else:
        form = ProductForm(instance=product)

    return render(request, 'products/product_form.html', {'form': form})


@login_required
def delete_product(request, pk):
    if not approved_vendor_required(request.user):
        raise PermissionDenied

    product = get_object_or_404(
        Product,
        pk=pk,
        vendor=request.user.vendor_profile
    )

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('vendor_products')

    return render(
        request,
        'products/confirm_delete.html',
        {'product': product}
    )


def catalog(request):
    products = Product.objects.filter(
        is_active=True,
        vendor__status='APPROVED'
    )

    search = request.GET.get('search', '')
    category_id = request.GET.get('category', '')

    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(brand__name__icontains=search)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    categories = Category.objects.all()

    return render(
        request,
        'products/catalog.html',
        {
            'products': products,
            'categories': categories,
            'search': search,
            'selected_category': category_id
        }
    )


def product_detail(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk,
        is_active=True,
        vendor__status='APPROVED'
    )

    return render(
        request,
        'products/product_detail.html',
        {'product': product}
    )

