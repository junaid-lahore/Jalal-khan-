#!/usr/bin/env python
import os
import django
import sys

# Add the project directory to the Python path
sys.path.append('e:/vs code data/New_Ecommerce')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from accounts.models import Product, User, SellerProfile

def check_and_create_products():
    # Check if there are any products
    products = Product.objects.all()
    print(f"Total products in database: {products.count()}")
    
    if products.count() == 0:
        print("No products found. Creating sample products...")
        
        # Check if we have a seller
        sellers = SellerProfile.objects.all()
        if sellers.count() == 0:
            print("No sellers found. Creating a sample seller...")
            # Create a test user first
            user, created = User.objects.get_or_create(
                email='test@seller.com',
                defaults={'name': 'Test Seller', 'is_active': True}
            )
            if created:
                user.set_password('testpassword')
                user.save()
            
            # Create seller profile
            seller = SellerProfile.objects.create(
                user=user,
                business_name='Test Store',
                business_type='individual',
                contact_name='Test Seller',
                contact_email='test@seller.com',
                phone_number='+1234567890',
                country='US',
                business_address='123 Test Street, Test City',
                product_categories=['electronics', 'fashion'],
                is_approved=True
            )
            print(f"Created seller: {seller}")
        else:
            seller = sellers.first()
            print(f"Using existing seller: {seller}")
        
        # Create sample products
        sample_products = [
            {
                'name': 'Wireless Headphones',
                'price': 99.99,
                'description': 'High-quality wireless headphones with noise cancellation',
                'category': 'electronics',
                'stock_quantity': 50
            },
            {
                'name': 'Smart Watch',
                'price': 199.99,
                'description': 'Feature-rich smartwatch with health monitoring',
                'category': 'electronics',
                'stock_quantity': 30
            },
            {
                'name': 'Cotton T-Shirt',
                'price': 24.99,
                'description': 'Comfortable cotton t-shirt in various colors',
                'category': 'fashion',
                'stock_quantity': 100
            },
            {
                'name': 'Running Shoes',
                'price': 89.99,
                'description': 'Lightweight running shoes for optimal performance',
                'category': 'sports',
                'stock_quantity': 40
            }
        ]
        
        for product_data in sample_products:
            product = Product.objects.create(
                seller=seller,
                **product_data
            )
            print(f"Created product: {product.name} - ${product.price}")
        
        print("Sample products created successfully!")
    else:
        print("Existing products:")
        for product in products:
            print(f"  - {product.name}: ${product.price} (Active: {product.is_active})")

if __name__ == "__main__":
    check_and_create_products()
