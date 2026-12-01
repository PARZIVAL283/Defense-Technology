
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import VendorRegistrationForm


def vendor_register(request):
    if request.method == 'POST':
        form = VendorRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Registration successful! Wait for Admin approval."
            )
            return redirect('vendor_register')

    else:
        form = VendorRegistrationForm()

    return render(
        request,
        'vendors/register.html',
        {'form': form}
    )
