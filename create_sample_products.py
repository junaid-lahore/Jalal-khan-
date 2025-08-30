#!/usr/bin/env python
import os
import django
import sys

# Add the project directory to the Python path
sys.path.append('e:/vs code data/New_Ecommerce')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

try:
    django.setup()
    
    from accounts.models import Product, User, SellerProfile
    
    # Check if we have any products
    product_count = Product.objects.count()
    print(f"Current products in database: {product_count}")
    
    if product_count == 0:
        print("Creating sample products...")
        
        # Create a test user if needed
        user, created = User.objects.get_or_create(
            email='test@seller.com',
            defaults={
                'name': 'Test Seller', 
                'is_active': True,
                'is_staff': True
            }
        )
        if created:
            user.set_password('testpassword')
            user.save()
            print("Created test user")
        
        # Create seller profile
        seller, created = SellerProfile.objects.get_or_create(
            user=user,
            defaults={
                'business_name': 'Test Store',
                'business_type': 'individual',
                'contact_name': 'Test Seller',
                'contact_email': 'test@seller.com',
                'phone_number': '+1234567890',
                'country': 'US',
                'business_address': '123 Test Street, Test City',
                'product_categories': ['electronics', 'fashion'],
                'is_approved': True
            }
        )
        if created:
            print("Created seller profile")
        
        # Create sample products
        products_data = [
            {
                'name': 'Wireless Headphones',
                'price': 99.99,
                'description': 'High-quality wireless headphones with noise cancellation',
                'category': 'electronics',
                'stock_quantity': 50,
                'is_active': True
            },
            {
                'name': 'Smart Watch',
                'price': 199.99,
                'description': 'Feature-rich smartwatch with health monitoring',
                'category': 'electronics',
                'stock_quantity': 30,
                'is_active': True
            },
            {
                'name': 'Cotton T-Shirt',
                'price': 24.99,
                'description': 'Comfortable cotton t-shirt in various colors',
                'category': 'fashion',
                'stock_quantity': 100,
                'is_active': True
            },
            {
                'name': 'Running Shoes',
                'price': 89.99,
                'description': 'Lightweight running shoes for optimal performance',
                'category': 'sports',
                'stock_quantity': 40,
                'is_active': True
            }
        ]
        
        for product_data in products_data:
            product = Product.objects.create(seller=seller, **product_data)
            print(f"Created product: {product.name} - ${product.price}")
        
        print("Sample products created successfully!")
    else:
        print("Products already exist in database:")
        for product in Product.objects.all():
            print(f"  - {product.name}: ${product.price}")
            
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
