from django.db import models
from django.db.models import Sum

class Category(models.Model):
    name = models.CharField(max_length=255)

    @property
    def fund_amount(self):
        return self.transactions.filter(transaction_type='income').aggregate(total=Sum('amount'))['total'] or 0

    @property
    def spent_amount(self):
        return self.transactions.filter(transaction_type='expense').aggregate(total=Sum('amount'))['total'] or 0

    @property
    def remaining_fund(self):
        return self.fund_amount - self.spent_amount

    def __str__(self):
        return self.name

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('income', 'Income'),
        ('expense', 'Expense'),
    )
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.FloatField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='transactions')
    description = models.TextField(blank=True, null=True)
    date = models.DateField()
    receipt = models.FileField(upload_to='receipts/', blank=True, null=True)

    def __str__(self):
        return f"{self.transaction_type} - ₹{self.amount} ({self.category.name})"
