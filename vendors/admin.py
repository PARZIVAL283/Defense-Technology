
from django.contrib import admin
from .models import VendorProfile


@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = (
        'business_name',
        'user',
        'phone',
        'status',
        'created_at'
    )

    list_filter = ('status',)
    search_fields = ('business_name', 'user__username')

    actions = ['approve_vendors', 'reject_vendors']

    @admin.action(description="Approve selected vendors")
    def approve_vendors(self, request, queryset):
        queryset.update(status='APPROVED')

    @admin.action(description="Reject selected vendors")
    def reject_vendors(self, request, queryset):
        queryset.update(status='REJECTED')
