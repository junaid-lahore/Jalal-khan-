from django import forms
from .models import SellerProfile, Product

class SellerRegistrationForm(forms.ModelForm):
    # Use a custom field for product categories to handle multiple selection properly
    product_categories = forms.MultipleChoiceField(
        choices=SellerProfile.PRODUCT_CATEGORIES,
        widget=forms.SelectMultiple(attrs={
            'class': 'form-select'
        }),
        required=False
    )
    
    class Meta:
        model = SellerProfile
        fields = [
            'business_name', 
            'business_type', 
            'contact_name', 
            'contact_email', 
            'phone_number', 
            'country', 
            'business_address', 
            'product_categories'
        ]
        widgets = {
            'business_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your business name'
            }),
            'business_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'contact_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter contact person name'
            }),
            'contact_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter business email'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number'
            }),
            'country': forms.Select(attrs={
                'class': 'form-select'
            }),
            'business_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter your business address'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add custom choices for country field
        self.fields['country'].choices = [
            ('', 'Select Country'),
            ('US', '🇺🇸 United States'),
            ('CA', '🇨🇦 Canada'),
            ('UK', '🇬🇧 United Kingdom'),
            ('DE', '🇩🇪 Germany'),
            ('CN', '🇨🇳 China'),
        ]
        
        # Set initial values for product categories if editing existing profile
        if self.instance and self.instance.pk:
            self.fields['product_categories'].initial = self.instance.product_categories
    
    def save(self, commit=True):
        # Convert the selected categories to JSON format before saving
        instance = super().save(commit=False)
        instance.product_categories = self.cleaned_data['product_categories']
        if commit:
            instance.save()
        return instance


class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultiFileField(forms.FileField):
    def clean(self, data, initial=None):
        if data in self.empty_values:
            return []
        files = list(data) if isinstance(data, (list, tuple)) else [data]
        cleaned = []
        for f in files:
            cleaned.append(super().clean(f, initial))
        return cleaned


SUBCATEGORY_OPTIONS = {
    'organic': [
        ('', 'Select Subcategory'),
        ('desi_ghee', 'Desi Ghee'),
        ('honey', 'Honey'),
        ('noodles', 'Noodles'),
    ],
    'fashion': [
        ('', 'Select Subcategory'),
        ('artificial_jewellery', 'Artificial Jewellery'),
    ],
    'sports': [
        ('', 'Select Subcategory'),
        ('fitness', 'Fitness'),
        ('outdoor', 'Outdoor'),
        ('team_sports', 'Team Sports'),
    ],
    'home': [
        ('', 'Select Subcategory'),
        ('detergents', 'Detergents'),
        ('dishwash', 'Dishwash'),
        ('floor_cleaner', 'Floor Cleaner'),
        ('bathroom_cleaner', 'Bathroom Cleaner'),
    ],
    'beauty': [
        ('', 'Select Subcategory'),
        ('skincare', 'Skincare'),
        ('makeup', 'Makeup'),
        ('haircare', 'Hair Care'),
        ('fragrance', 'Fragrance'),
    ],
    'automotive': [
        ('', 'Select Subcategory'),
        ('car_accessories', 'Car Accessories'),
        ('bike_accessories', 'Bike Accessories'),
        ('lubricants', 'Lubricants & Oils'),
        ('car_care', 'Car Care'),
    ],
    'electronics': [
        ('', 'Select Subcategory'),
        ('mobiles', 'Mobiles'),
        ('laptops', 'Laptops'),
        ('audio', 'Audio'),
        ('accessories', 'Accessories'),
    ],
    'deals': [
        ('', 'Select Subcategory'),
        ('flash_sale', 'Flash Sale'),
        ('clearance', 'Clearance'),
    ],
}


class ProductForm(forms.ModelForm):
    images = MultiFileField(
        widget=MultiFileInput(attrs={'class': 'form-control', 'multiple': True}),
        required=False,
        help_text='You can select multiple images'
    )
    subcategory = forms.ChoiceField(
        choices=[('', 'Select Subcategory')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'specifications', 'shipping_info', 'key_features', 'image', 'images', 'category', 'subcategory', 'stock_quantity', 'flash_deal_ends_at']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price (Rs.)',
                'step': '0.01',
                'min': '0'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter product description'
            }),
            'specifications': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter technical specifications, materials, size, etc.'
            }),
            'shipping_info': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter shipping details (delivery time, return policy, etc.)'
            }),
            'key_features': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'List key features, one per line'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'stock_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter stock quantity',
                'min': '0'
            }),
            'flash_deal_ends_at': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Restrict categories to navbar set
        ALLOWED_CATEGORY_CHOICES = [
            ('organic', 'Organic Food'),
            ('fashion', 'Fashion'),
            ('home', 'Cleaning Products'),
            ('sports', 'Sports'),
            ('beauty', 'Beauty'),
            ('automotive', 'Automotive'),
            ('electronics', 'Electronics'),
            ('deals', 'Flash Deals'),
        ]
        self.fields['category'].choices = ALLOWED_CATEGORY_CHOICES

        # Set subcategory choices dynamically based on selected category
        selected_category = None
        if self.data.get('category'):
            selected_category = self.data.get('category')
        elif self.instance and getattr(self.instance, 'category', None):
            selected_category = self.instance.category

        if selected_category in SUBCATEGORY_OPTIONS:
            self.fields['subcategory'].choices = SUBCATEGORY_OPTIONS[selected_category]
        else:
            self.fields['subcategory'].choices = [('', 'No subcategories')]
