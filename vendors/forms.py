
from django import forms
from django.contrib.auth import get_user_model
from .models import VendorProfile

User = get_user_model()


class VendorRegistrationForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput
    )
    business_name = forms.CharField(max_length=200)
    phone = forms.CharField(max_length=20)
    address = forms.CharField(
        widget=forms.Textarea
    )

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            role=User.Role.VENDOR
        )

        VendorProfile.objects.create(
            user=user,
            business_name=self.cleaned_data['business_name'],
            phone=self.cleaned_data['phone'],
            address=self.cleaned_data['address']
        )

        return user
