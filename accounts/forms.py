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


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'image', 'category', 'stock_quantity']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price',
                'step': '0.01',
                'min': '0'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter product description'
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
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set category choices from Product model
        self.fields['category'].choices = Product.CATEGORY_CHOICES
