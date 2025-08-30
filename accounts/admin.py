from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import *

class UserAdmin(BaseUserAdmin):
    model = User  
    list_display = ('email', 'name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active', 'date_joined')
    search_fields = ('email', 'name')
    ordering = ('email',)  # <-- Tuple ka comma zaroori hai

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('name',)}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'is_staff', 'is_active'),
        }),
    )

admin.site.register(User, UserAdmin)
admin.site.register(Product)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer_name', 'customer_email', 'total_amount', 'status_display', 'payment_status_display', 'created_at')
    list_filter = ('status', 'payment_status', 'created_at')
    search_fields = ('order_number', 'customer_name', 'customer_email', 'user__email')
    ordering = ('-created_at',)

    def status_display(self, obj):
        return obj.get_status_display()
    status_display.short_description = 'Status'
    status_display.admin_order_field = 'status'

    def payment_status_display(self, obj):
        return obj.get_payment_status_display()
    payment_status_display.short_description = 'Payment'
    payment_status_display.admin_order_field = 'payment_status'

admin.site.register(Order, OrderAdmin)
admin.site.register(SellerProfile)
