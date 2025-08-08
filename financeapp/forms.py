from django import forms
from .models import Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']  # fund_amount is now calculated dynamically
        labels = {
            'name': 'Category Name',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }
