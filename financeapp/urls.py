from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_transaction, name='add_transaction'),
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('category/add/', views.add_category, name='add_category'),
    path('categories/', views.view_categories, name='view_categories'),
    path('expenses/', views.itemized_expenses, name='itemized_expenses'),
    path('logbook/', views.transaction_log, name='transaction_log'),
    path('upload-excel/', views.upload_excel_view, name='upload_excel'),
    path('upload-subject/', views.upload_excel, name='upload-subject'),
]