from django.contrib import admin
from .models import Category, Transaction

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'fund_amount', 'spent_amount', 'remaining_fund']
    readonly_fields = ['fund_amount', 'spent_amount', 'remaining_fund']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_type', 'amount', 'category', 'date']
