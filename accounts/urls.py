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

    # Shopping, cart, and wishlist routes
    path('shopping/', views.shopping_view, name='shopping'),
    path('product/<int:product_id>/', views.product_detail_view, name='product_detail'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/clear/', views.clear_wishlist_view, name='clear_wishlist'),
    path('wishlist/add-all-to-cart/', views.add_all_favorites_to_cart_view, name='add_all_favorites_to_cart'),
    path('toggle-favorite/<int:product_id>/', views.toggle_favorite_view, name='toggle_favorite'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('update-cart/<int:item_id>/', views.update_cart_quantity_view, name='update_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('cart-summary/', views.cart_summary_view, name='cart_summary'),

    # Checkout and order routes
    path('checkout/', views.checkout_view, name='checkout'),
    path('place-order/', views.place_order_view, name='place_order'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation_view, name='order_confirmation'),
    path('order-detail/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('track-order/<str:order_number>/', views.track_order_view, name='track_order'),
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('payment/<int:order_id>/', views.payment_view, name='payment'),
    path('payment-success/<int:order_id>/', views.payment_success_view, name='payment_success'),
    path('cancel-order/<int:order_id>/', views.cancel_order_view, name='cancel_order'),
    path('confirm-delivery/<int:order_id>/', views.confirm_delivery_view, name='confirm_delivery'),
    path('admin/process-orders/', views.admin_process_orders_view, name='admin_process_orders'),
    path('admin/advance-order/<int:order_id>/', views.advance_order_view, name='advance_order'),

    # Category routes
    path('electronics/', views.electronics_view, name='electronics'),
    path('fashion/', views.fashion_view, name='fashion'),
    path('home/', views.home_view, name='home'),
    path('sports/', views.sports_view, name='sports'),
    path('organic/', views.organic_view, name='organic'),
    path('deals/', views.deals_view, name='deals'),
    path('beauty/', views.beauty_view, name='beauty'),
    path('beauty.html', views.beauty_view),
    path('automotive/', views.automotive_view, name='automotive'),
    path('automotive.html', views.automotive_view),
]
