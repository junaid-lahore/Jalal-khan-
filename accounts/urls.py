from django.urls import path
from . import views

urlpatterns = [
    # Template-based authentication + OTP routes
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('resend-otp/', views.resend_otp_view, name='resend_otp'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('seller_register/', views.seller_register, name='seller_register'),
    path('seller_dashboard/', views.seller_dashboard, name='seller_dashboard'),
    
    # Product management routes
    path('add-product/', views.add_product_view, name='add_product'),
    path('seller-products/', views.seller_products_view, name='seller_products'),
    
    # Forgot password routes
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
    path('set-password/', views.set_new_password_view, name='set_password'),
    
    # Shopping and cart routes
    path('shopping/', views.shopping_view, name='shopping'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('update-cart/<int:item_id>/', views.update_cart_quantity_view, name='update_cart'),
    path('cart/', views.cart_view, name='cart'),

    # Category routes
    path('electronics/', views.electronics_view, name='electronics'),
    path('fashion/', views.fashion_view, name='fashion'),
    path('home/', views.home_view, name='home'),
    path('sports/', views.sports_view, name='sports'),
    path('deals/', views.deals_view, name='deals'),
]
