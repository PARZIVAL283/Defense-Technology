
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def vendor_login(request):

    if request.user.is_authenticated:
        if request.user.role == 'VENDOR':
            return redirect('vendor_products')
        return redirect('home')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.role == 'VENDOR':

            if not hasattr(user, 'vendor_profile'):
                messages.error(request, "Vendor profile not found.")

            elif user.vendor_profile.status == 'PENDING':
                messages.warning(
                    request,
                    "Your account is waiting for Admin approval."
                )

            elif user.vendor_profile.status == 'REJECTED':
                messages.error(
                    request,
                    "Your vendor application was rejected."
                )

            else:
                login(request, user)
                return redirect('vendor_products')

        else:
            messages.error(
                request,
                "Invalid vendor username or password."
            )

    return render(request, 'accounts/vendor_login.html')


def vendor_logout(request):
    if request.user.is_authenticated:
        logout(request)

    return redirect('vendor_login')



from .forms import CustomerRegistrationForm


def customer_register(request):

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                "Account created successfully! Please log in."
            )

            return redirect('customer_login')

    else:
        form = CustomerRegistrationForm()

    return render(
        request,
        'accounts/customer_register.html',
        {'form': form}
    )



def customer_login(request):

    if request.user.is_authenticated:
        if request.user.role == 'CUSTOMER':
            return redirect('catalog')
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.role == 'CUSTOMER':
            login(request, user)
            return redirect('catalog')

        messages.error(
            request,
            "Invalid customer username or password."
        )

    return render(request, 'accounts/customer_login.html')


def customer_logout(request):
    if request.user.is_authenticated:
        logout(request)

    return redirect('customer_login')
