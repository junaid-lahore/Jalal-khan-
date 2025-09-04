from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
import random
import logging
from django.db.models import Q

from .models import User, Product, CartItem, SellerProfile, Order, OrderItem, Favorite
from .forms import SellerRegistrationForm, ProductForm
from .utils import send_otp_email, send_password_reset_email

logger = logging.getLogger(__name__)


def index(request):
    featured_products = Product.objects.filter(is_active=True)[:8]
    flash_deals = (
        Product.objects.filter(is_active=True)
        .filter(Q(category='deals') | Q(subcategory='flash_sale'))
        .order_by('-updated_at')[:8]
    )

    # Recommended products: personalize if user has favorites, else show latest
    recommended_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    if request.user.is_authenticated:
        fav_categories = list(
            Favorite.objects.filter(user=request.user)
            .values_list('product__category', flat=True)
            .distinct()
        )
        if fav_categories:
            recommended_products = (
                Product.objects.filter(is_active=True, category__in=fav_categories)
                .order_by('-created_at')[:8]
            )

    context = {
        'featured_products': featured_products,
        'flash_deals': flash_deals,
        'recommended_products': recommended_products,
    }
    return render(request, 'index.html', context)


@login_required
def seller_register(request):
    try:
        SellerProfile.objects.get(user=request.user)
        messages.info(request, 'You already have a seller profile.')
        return redirect('seller_dashboard')
    except SellerProfile.DoesNotExist:
        pass

    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST)
        if form.is_valid():
            seller_profile = form.save(commit=False)
            seller_profile.user = request.user
            seller_profile.save()
            messages.success(request, 'Seller profile created successfully! Your store is now ready.')
            return redirect('seller_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SellerRegistrationForm()

    return render(request, 'seller-register.html', {'form': form})


@login_required
def seller_dashboard(request):
    try:
        seller_profile = SellerProfile.objects.get(user=request.user)
        product_count = Product.objects.filter(seller=seller_profile).count()
        context = {
            'seller_profile': seller_profile,
            'has_store': True,
            'product_count': product_count,
        }
    except SellerProfile.DoesNotExist:
        context = {
            'has_store': False,
            'product_count': 0,
        }
        messages.info(request, 'Complete your seller registration to access the dashboard.')
    return render(request, 'seller-dashboard.html', context)


@login_required
def add_product_view(request):
    try:
        seller_profile = SellerProfile.objects.get(user=request.user)
    except SellerProfile.DoesNotExist:
        messages.error(request, 'You need to complete seller registration first.')
        return redirect('seller_register')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = seller_profile
            product.save()

            # Save multiple images if provided
            try:
                images = form.cleaned_data.get('images') or request.FILES.getlist('images')
                from .models import ProductImage
                failed_count = 0
                for img in images:
                    try:
                        ProductImage.objects.create(product=product, image=img)
                    except Exception:
                        failed_count += 1
                if failed_count:
                    messages.warning(request, f"{failed_count} additional image(s) could not be saved.")
            except Exception:
                messages.warning(request, "Additional images could not be processed.")

            messages.success(request, 'Product added successfully!')
            return redirect('seller_products')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm()

    return render(request, 'add-product.html', {'form': form})


@login_required
def seller_products_view(request):
    try:
        seller_profile = SellerProfile.objects.get(user=request.user)
        products = Product.objects.filter(seller=seller_profile).order_by('-created_at')
    except SellerProfile.DoesNotExist:
        messages.error(request, 'You need to complete seller registration first.')
        return redirect('seller_register')

    return render(request, 'seller-products.html', {'products': products})


def register_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        name = request.POST.get('name')
        password = request.POST.get('password')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
            return redirect('register')

        otp = str(random.randint(100000, 999999))

        user = User.objects.create_user(
            email=email,
            name=name,
            password=password,
            is_active=False,
            otp=otp,
            otp_created_at=timezone.now(),
        )

        email_sent = send_otp_email(email, otp)

        if email_sent:
            messages.success(request, f'OTP sent to {email}! Please check your inbox.')
            logger.info(f"OTP email sent successfully to {email}")
        else:
            logger.error(f"Failed to send OTP email to {email}")
            messages.error(request, 'Failed to send OTP. Please try again.')
            user.delete()
            return redirect('register')

        request.session['email'] = email
        return redirect('verify_otp')

    return render(request, 'register.html')


def verify_otp_view(request):
    email = request.session.get('email')

    if not email:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    if request.method == 'POST':
        otp = request.POST.get('otp')

        try:
            user = User.objects.get(email=email, otp=otp)

            time_difference = timezone.now() - user.otp_created_at
            if time_difference > timedelta(minutes=5):
                messages.error(request, 'OTP has expired. Please request a new one.')
                user.otp = None
                user.otp_created_at = None
                user.save()
                return redirect('verify_otp')

            user.is_active = True
            user.otp = None
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('index')
        except User.DoesNotExist:
            messages.error(request, 'Invalid OTP')

    return render(request, 'verify_otp.html', {'email': email})


def resend_otp_view(request):
    email = request.session.get('email')
    if not email:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    try:
        user = User.objects.get(email=email)
        otp = str(random.randint(100000, 999999))
        user.otp = otp
        user.otp_created_at = timezone.now()
        user.save()

        email_sent = send_otp_email(email, otp)

        if email_sent:
            messages.success(request, f'New OTP sent to {email}!')
            logger.info(f"Resent OTP email to {email}")
        else:
            logger.error(f"Failed to resend OTP email to {email}")
            messages.error(request, 'Failed to resend OTP. Please try again.')
    except User.DoesNotExist:
        messages.error(request, 'User not found!')

    return redirect('verify_otp')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                return redirect('index')
            else:
                messages.error(request, 'Please verify your email first!')
        else:
            messages.error(request, 'Invalid credentials')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')

        try:
            user = User.objects.get(email=email)
            otp = str(random.randint(100000, 999999))
            user.otp = otp
            user.otp_created_at = timezone.now()
            user.save()

            email_sent = send_password_reset_email(email, otp)

            if email_sent:
                messages.success(request, f'Password reset OTP sent to {email}! Please check your inbox.')
                logger.info(f"Password reset OTP email sent successfully to {email}")
                request.session['reset_email'] = email
                return redirect('reset_password')
            else:
                logger.error(f"Failed to send password reset OTP email to {email}")
                messages.error(request, 'Failed to send OTP. Please try again.')

        except User.DoesNotExist:
            messages.error(request, 'No account found with this email address.')

    return render(request, 'forgot_password.html')


def reset_password_view(request):
    email = request.session.get('reset_email')

    if not email:
        messages.error(request, 'Session expired. Please request password reset again.')
        return redirect('forgot_password')

    if request.method == 'POST':
        otp = request.POST.get('otp')

        try:
            user = User.objects.get(email=email, otp=otp)

            time_difference = timezone.now() - user.otp_created_at
            if time_difference > timedelta(minutes=5):
                messages.error(request, 'OTP has expired. Please request a new one.')
                user.otp = None
                user.otp_created_at = None
                user.save()
                return redirect('reset_password')

            request.session['verified_email'] = email
            user.otp = None
            user.save()
            messages.success(request, 'OTP verified successfully. Please set your new password.')
            return redirect('set_password')

        except User.DoesNotExist:
            messages.error(request, 'Invalid OTP')

    return render(request, 'reset_password.html', {'email': email})


def set_new_password_view(request):
    email = request.session.get('verified_email')

    if not email:
        messages.error(request, 'Session expired. Please start the password reset process again.')
        return redirect('forgot_password')

    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('set_password')

        try:
            user = User.objects.get(email=email)
            user.set_password(password)
            user.save()

            if 'reset_email' in request.session:
                del request.session['reset_email']
            if 'verified_email' in request.session:
                del request.session['verified_email']

            messages.success(request, 'Password reset successfully! You can now login with your new password.')
            logger.info(f"Password reset successfully for user: {email}")
            return redirect('login')

        except User.DoesNotExist:
            messages.error(request, 'User not found. Please try again.')

    return render(request, 'set_password.html')


@login_required
def shopping_view(request):
    products = Product.objects.all()
    favorite_ids = []
    if request.user.is_authenticated:
        favorite_ids = list(Favorite.objects.filter(user=request.user).values_list('product_id', flat=True))
    return render(request, 'shopping.html', {'products': products, 'favorite_product_ids': favorite_ids})


@login_required
def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        if request.headers.get('Content-Type') == 'application/json':
            import json
            try:
                data = json.loads(request.body)
                quantity = int(data.get('quantity', 1))
            except (json.JSONDecodeError, ValueError):
                quantity = 1
        else:
            try:
                quantity = int(request.POST.get('quantity', 1))
            except (TypeError, ValueError):
                quantity = 1

        cart_item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': quantity},
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Product added to cart!',
                'cart_count': CartItem.objects.filter(user=request.user).count(),
            })

        messages.success(request, 'Product added to cart!')
        return redirect('cart')

    return redirect('cart')


@login_required
def checkout_view(request):
    cart_items = CartItem.objects.filter(user=request.user)

    if request.method == 'POST':
        if not cart_items.exists():
            messages.error(request, 'Your cart is empty.')
            return redirect('cart')

        total_amount = sum(item.total_price for item in cart_items)
        shipping_address = request.POST.get('shipping_address')
        billing_address = request.POST.get('billing_address', shipping_address)
        customer_name = request.POST.get('customer_name')
        customer_email = request.POST.get('customer_email')
        customer_phone = request.POST.get('customer_phone')

        if not shipping_address or not shipping_address.strip():
            messages.error(request, 'Shipping address is required.')
            return redirect('checkout')
        if not customer_name or not customer_name.strip():
            messages.error(request, 'Customer name is required.')
            return redirect('checkout')
        if not customer_email or not customer_email.strip():
            messages.error(request, 'Customer email is required.')
            return redirect('checkout')

        order = Order.objects.create(
            user=request.user,
            total_amount=total_amount,
            shipping_address=shipping_address.strip(),
            billing_address=billing_address.strip() if billing_address else shipping_address.strip(),
            customer_name=customer_name.strip(),
            customer_email=customer_email.strip(),
            customer_phone=customer_phone.strip() if customer_phone else None,
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )

        cart_items.delete()

        messages.success(request, 'Order placed!')
        return redirect('order_detail', order_id=order.id)

    cart_total = sum(item.total_price for item in cart_items)
    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
    })


@login_required
def order_confirmation_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return redirect('order_detail', order_id=order.id)


@login_required
def order_detail_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_detail.html', {'order': order})


@login_required
def track_order_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    status_steps = [
        {'name': 'Order Placed', 'status': 'pending', 'completed': True},
        {'name': 'Payment Confirmed', 'status': 'confirmed', 'completed': order.status in ['confirmed', 'processing', 'shipped', 'delivered', 'completed']},
        {'name': 'Processing', 'status': 'processing', 'completed': order.status in ['processing', 'shipped', 'delivered', 'completed']},
        {'name': 'Shipped', 'status': 'shipped', 'completed': order.status in ['shipped', 'delivered', 'completed']},
        {'name': 'Delivered', 'status': 'delivered', 'completed': order.status in ['delivered', 'completed']},
        {'name': 'Completed', 'status': 'completed', 'completed': order.status == 'completed'},
    ]

    return render(request, 'track_order.html', {
        'order': order,
        'status_steps': status_steps,
    })


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})


@login_required
def payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.payment_status == 'paid':
        messages.info(request, 'This order has already been paid.')
        return redirect('order_detail', order_id=order.id)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        if payment_method == 'cod':
            order.status = 'confirmed'
            order.save()
            messages.success(request, 'Order confirmed! You will pay upon delivery.')
            return redirect('order_detail', order_id=order.id)

        if payment_method == 'card':
            success = random.choice([True, True, True, False])
            if success:
                order.payment_status = 'paid'
                order.status = 'confirmed'
                order.save()
                messages.success(request, 'Payment successful! Your order has been confirmed.')
                return redirect('order_detail', order_id=order.id)
            else:
                order.payment_status = 'failed'
                order.save()
                messages.error(request, 'Payment failed. Please try again.')

    return render(request, 'payment.html', {'order': order})


@login_required
def payment_success_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.payment_status != 'paid':
        order.payment_status = 'paid'
    if order.status == 'pending':
        order.status = 'confirmed'
    order.save()
    messages.success(request, 'Payment successful! Your order has been confirmed.')
    return redirect('order_detail', order_id=order.id)


@login_required
def cancel_order_view(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, user=request.user)

        if order.status in ['pending', 'confirmed']:
            order.status = 'cancelled'
            order.save()

            if order.payment_status == 'paid':
                order.payment_status = 'refunded'
                order.save()

            return JsonResponse({'success': True, 'message': 'Order cancelled successfully'})
        else:
            return JsonResponse({'success': False, 'message': 'Order cannot be cancelled at this stage'})

    return JsonResponse({'success': False, 'message': 'Invalid request'})


@login_required
def confirm_delivery_view(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, user=request.user)

        if order.status == 'delivered':
            order.status = 'completed'
            order.save()
            return JsonResponse({'success': True, 'message': 'Delivery confirmed! Thank you for your order.'})
        else:
            return JsonResponse({'success': False, 'message': 'Order is not in delivered status'})

    return JsonResponse({'success': False, 'message': 'Invalid request'})


@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.total_price for item in cart_items)
    shipping_cost = 0
    tax_amount = 0
    cart_total = subtotal + shipping_cost + tax_amount
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'cart_subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'tax_amount': tax_amount,
        'cart_total': cart_total,
    })


@login_required
def remove_from_cart_view(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    return JsonResponse({'success': True})


@login_required
def update_cart_quantity_view(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
        if request.headers.get('Content-Type') == 'application/json':
            import json
            try:
                data = json.loads(request.body)
                quantity = int(data.get('quantity', 1))
            except (json.JSONDecodeError, ValueError):
                quantity = 1
        else:
            try:
                quantity = int(request.POST.get('quantity', 1))
            except (TypeError, ValueError):
                quantity = 1

        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()

            subtotal = sum(item.total_price for item in CartItem.objects.filter(user=request.user))
            return JsonResponse({
                'success': True,
                'message': 'Cart updated!',
                'item_total': float(cart_item.total_price),
                'cart_total': float(subtotal),
            })

    return redirect('cart')


@login_required
def cart(request):
    return cart_view(request)


@login_required
def cart_summary_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.total_price for item in cart_items)
    shipping_cost = 0
    tax_amount = 0
    total = subtotal + shipping_cost + tax_amount
    return JsonResponse({
        'success': True,
        'subtotal': float(subtotal),
        'shipping': float(shipping_cost),
        'tax': float(tax_amount),
        'total': float(total),
    })


# Category views

def organic_view(request):
    qs = Product.objects.filter(category='organic', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    products = qs[:12]
    return render(request, 'organic.html', {'products': products, 'selected_subcategory': sub})


def electronics_view(request):
    qs = Product.objects.filter(category='electronics', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    return render(request, 'electronics.html', {'products': qs, 'selected_subcategory': sub})


def fashion_view(request):
    qs = Product.objects.filter(category='fashion', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    return render(request, 'fashion.html', {'products': qs, 'selected_subcategory': sub})


def home_view(request):
    qs = Product.objects.filter(category='home', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    return render(request, 'home.html', {'products': qs, 'selected_subcategory': sub})


def sports_view(request):
    qs = Product.objects.filter(category='sports', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    return render(request, 'sports.html', {'products': qs, 'selected_subcategory': sub})


def deals_view(request):
    deals_products = (
        Product.objects.filter(is_active=True)
        .filter(Q(category='deals') | Q(subcategory='flash_sale'))
        .order_by('-updated_at')
    )
    return render(request, 'deals.html', {'products': deals_products})


def beauty_view(request):
    qs = Product.objects.filter(category='beauty', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    return render(request, 'beauty.html', {'products': qs, 'selected_subcategory': sub})


def automotive_view(request):
    qs = Product.objects.filter(category='automotive', is_active=True)
    sub = request.GET.get('sub')
    if sub:
        qs = qs.filter(subcategory=sub)
    return render(request, 'automotive.html', {'products': qs, 'selected_subcategory': sub})


# Place Order page (review + AJAX place)
@login_required
def place_order_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')

    cart_subtotal = sum(item.total_price for item in cart_items)
    shipping_cost = 5.99
    tax_amount = round(float(cart_subtotal) * 0.08, 2)
    cart_total = float(cart_subtotal) + float(shipping_cost) + float(tax_amount)

    default_address = f"{request.user.name}\n123 Main Street\nCity, State 12345\nCountry"

    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        shipping_address = request.POST.get('shipping_address') or default_address
        customer_name = request.POST.get('customer_name') or request.user.name
        customer_email = request.POST.get('customer_email') or request.user.email
        customer_phone = request.POST.get('customer_phone') or ''

        try:
            order = Order.objects.create(
                user=request.user,
                total_amount=cart_total,
                shipping_address=shipping_address.strip(),
                billing_address=shipping_address.strip(),
                customer_name=customer_name.strip(),
                customer_email=customer_email.strip(),
                customer_phone=customer_phone.strip() or None,
            )
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price,
                )
            cart_items.delete()

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'order_number': order.order_number,
                    'order_date': order.created_at.strftime('%B %d, %Y'),
                    'total_amount': float(order.total_amount),
                    'customer_email': order.customer_email,
                })
            return redirect('order_detail', order_id=order.id)
        except Exception as e:
            if is_ajax:
                return JsonResponse({'success': False, 'message': f'Error creating order: {str(e)}'})
            messages.error(request, 'Failed to place order. Please try again.')
            return redirect('cart')

    return render(request, 'place_order.html', {
        'cart_items': cart_items,
        'cart_subtotal': cart_subtotal,
        'shipping_cost': shipping_cost,
        'tax_amount': tax_amount,
        'cart_total': cart_total,
        'shipping_address': default_address,
    })

@login_required
def toggle_favorite_view(request, product_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

    product = get_object_or_404(Product, id=product_id)
    fav, created = Favorite.objects.get_or_create(user=request.user, product=product)
    if created:
        status = 'added'
    else:
        fav.delete()
        status = 'removed'

    fav_count = Favorite.objects.filter(user=request.user).count()
    return JsonResponse({'success': True, 'status': status, 'favorites_count': fav_count})


@login_required
def wishlist_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('product').order_by('-created_at')
    total_value = sum(f.product.price for f in favorites)
    products = [f.product for f in favorites]
    return render(request, 'wishlist.html', {
        'favorites': favorites,
        'products': products,
        'favorites_total_value': total_value,
    })


@login_required
def clear_wishlist_view(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
    Favorite.objects.filter(user=request.user).delete()
    return JsonResponse({'success': True})


@login_required
def add_all_favorites_to_cart_view(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
    favorites = Favorite.objects.filter(user=request.user).select_related('product')
    added = 0
    for fav in favorites:
        cart_item, created = CartItem.objects.get_or_create(user=request.user, product=fav.product, defaults={'quantity': 1})
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        added += 1
    cart_count = CartItem.objects.filter(user=request.user).count()
    return JsonResponse({'success': True, 'added': added, 'cart_count': cart_count})


def product_detail_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'product-detail.html', {'product': product})


# Admin order processing utilities

def auto_process_orders():
    now = timezone.now()
    processed_count = 0

    confirmed_orders = Order.objects.filter(
        status='confirmed',
        payment_status='paid',
        updated_at__lte=now - timedelta(hours=1),
    )
    for order in confirmed_orders:
        order.status = 'processing'
        order.save()
        processed_count += 1

    processing_orders = Order.objects.filter(
        status='processing',
        updated_at__lte=now - timedelta(days=2),
    )
    for order in processing_orders:
        order.status = 'shipped'
        order.save()
        processed_count += 1

    shipped_orders = Order.objects.filter(
        status='shipped',
        updated_at__lte=now - timedelta(days=3),
    )
    for order in shipped_orders:
        delivery_days = random.randint(3, 7)
        if order.updated_at <= now - timedelta(days=delivery_days):
            order.status = 'delivered'
            order.save()
            processed_count += 1

    delivered_orders = Order.objects.filter(
        status='delivered',
        updated_at__lte=now - timedelta(days=7),
    )
    for order in delivered_orders:
        order.status = 'completed'
        order.save()
        processed_count += 1

    return processed_count


@login_required
def admin_process_orders_view(request):
    if not request.user.is_staff:
        messages.error(request, 'Admin access required.')
        return redirect('index')

    if request.method == 'POST':
        processed = auto_process_orders()
        messages.success(request, f'Processed {processed} orders successfully!')

    orders = Order.objects.all()
    status_counts = {}
    for order in orders:
        status_counts[order.status] = status_counts.get(order.status, 0) + 1

    context = {
        'orders': orders.order_by('-created_at')[:20],
        'status_counts': status_counts,
        'total_orders': orders.count(),
    }

    return render(request, 'admin_orders.html', context)


@login_required
def advance_order_view(request, order_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'Admin access required'})

    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)

        status_progression = {
            'pending': 'confirmed',
            'confirmed': 'processing',
            'processing': 'shipped',
            'shipped': 'delivered',
            'delivered': 'completed',
        }

        if order.status in status_progression:
            new_status = status_progression[order.status]
            order.status = new_status
            order.save()
            return JsonResponse({'success': True, 'message': f'Order advanced to {new_status.title()}', 'new_status': new_status})
        else:
            return JsonResponse({'success': False, 'message': 'Order cannot be advanced further'})

    return JsonResponse({'success': False, 'message': 'Invalid request method'})
