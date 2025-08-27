from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import random
import logging
from .models import User, Product, CartItem, SellerProfile
from .forms import SellerRegistrationForm, ProductForm
from .utils import send_otp_email, send_password_reset_email

logger = logging.getLogger(__name__)

def index(request):
    """Home page view"""
    # Get some featured products to display on the home page
    featured_products = Product.objects.filter(is_active=True)[:8]  # Get first 8 active products
    return render(request, 'index.html', {'featured_products': featured_products})

@login_required
def seller_register(request):
    """Seller registration page with form handling"""
    # Check if user already has a seller profile
    try:
        seller_profile = SellerProfile.objects.get(user=request.user)
        messages.info(request, 'You already have a seller profile.')
        return redirect('seller_dashboard')
    except SellerProfile.DoesNotExist:
        pass

    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST)
        if form.is_valid():
            # Save seller profile linked to the current user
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
    """Seller dashboard page with store info"""
    try:
        seller_profile = SellerProfile.objects.get(user=request.user)
        # Get product count for the seller
        product_count = Product.objects.filter(seller=seller_profile).count()
        context = {
            'seller_profile': seller_profile,
            'has_store': True,
            'product_count': product_count
        }
    except SellerProfile.DoesNotExist:
        context = {
            'has_store': False,
            'product_count': 0
        }
        messages.info(request, 'Complete your seller registration to access the dashboard.')
    
    return render(request, 'seller-dashboard.html', context)


@login_required
def add_product_view(request):
    """View for adding new products"""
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
            messages.success(request, 'Product added successfully!')
            return redirect('seller_products')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm()
    
    return render(request, 'add-product.html', {'form': form})


@login_required
def seller_products_view(request):
    """View for displaying seller's products"""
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
        
        # Generate OTP
        otp = str(random.randint(100000, 999999))
        
        # Create user but set is_active to False
        user = User.objects.create_user(
            email=email,
            name=name,
            password=password,
            is_active=False,
            otp=otp,
            otp_created_at=timezone.now()
        )
        
        # Send OTP email using utility function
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
            
            # Check if OTP has expired (5 minutes)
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
    
    # Pass email to template context for display
    return render(request, 'verify_otp.html', {'email': email})
            
def resend_otp_view(request):
    """Resend OTP to user's email"""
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
        
        # Send OTP email using utility function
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
    """Handle forgot password request"""
    if request.method == 'POST':
        email = request.POST.get('email')
        
        try:
            user = User.objects.get(email=email)
            
            # Generate OTP for password reset
            otp = str(random.randint(100000, 999999))
            user.otp = otp
            user.otp_created_at = timezone.now()
            user.save()
            
            # Send password reset OTP email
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
    """Handle password reset with OTP verification"""
    email = request.session.get('reset_email')
    
    if not email:
        messages.error(request, 'Session expired. Please request password reset again.')
        return redirect('forgot_password')
    
    if request.method == 'POST':
        otp = request.POST.get('otp')
        
        try:
            user = User.objects.get(email=email, otp=otp)
            
            # Check if OTP has expired (5 minutes)
            time_difference = timezone.now() - user.otp_created_at
            if time_difference > timedelta(minutes=5):
                messages.error(request, 'OTP has expired. Please request a new one.')
                user.otp = None
                user.otp_created_at = None
                user.save()
                return redirect('reset_password')

            # OTP verified successfully, proceed to set new password
            request.session['verified_email'] = email
            user.otp = None
            user.save()
            messages.success(request, 'OTP verified successfully. Please set your new password.')
            return redirect('set_password')
            
        except User.DoesNotExist:
            messages.error(request, 'Invalid OTP')
    
    return render(request, 'reset_password.html', {'email': email})

def set_new_password_view(request):
    """Set new password after OTP verification"""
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
            
            # Clear session data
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
    return render(request, 'shopping.html', {'products': products})
    
@login_required
def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': 'Product added to cart!',
            'cart_count': CartItem.objects.filter(user=request.user).count()
        })
    
    messages.success(request, 'Product added to cart!')
    return redirect('shopping')

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.total_price for item in cart_items)
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def remove_from_cart_view(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Product removed from cart!')
    return redirect('cart')

@login_required
def update_cart_quantity_view(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Cart updated!',
                    'item_total': float(cart_item.total_price),
                    'cart_total': float(sum(item.total_price for item in CartItem.objects.filter(user=request.user)))
                })
    
    return redirect('cart')

# Legacy cart function for backward compatibility
@login_required
def cart(request):
    return cart_view(request)

# Category views
def electronics_view(request):
    """View for electronics category"""
    electronics_products = Product.objects.filter(category='electronics', is_active=True)
    return render(request, 'electronics.html', {'products': electronics_products})

def fashion_view(request):
    """View for fashion category"""
    fashion_products = Product.objects.filter(category='fashion', is_active=True)
    return render(request, 'fashion.html', {'products': fashion_products})

def home_view(request):
    """View for home & living category"""
    home_products = Product.objects.filter(category='home', is_active=True)
    return render(request, 'home.html', {'products': home_products})

def sports_view(request):
    """View for sports category"""
    sports_products = Product.objects.filter(category='sports', is_active=True)
    return render(request, 'sports.html', {'products': sports_products})

def deals_view(request):
    """View for flash deals - show products with discounts or special offers"""
    # For now, show all active products, can be enhanced later for actual deals
    deals_products = Product.objects.filter(is_active=True)[:12]  # Show 12 products
    return render(request, 'deals.html', {'products': deals_products})
