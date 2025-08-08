from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Category, Transaction
from .forms import CategoryForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum
import calendar
from django.db.models.functions import TruncMonth
from .models import Transaction
import json
import pandas as pd
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.core.files.storage import default_storage
from collections import defaultdict


def is_finance_user(user):
    return user.is_authenticated and getattr(user, 'is_finance_user', False)

@login_required
@user_passes_test(is_finance_user)



def dashboard(request):
    # Total values
    income = sum(t.amount for t in Transaction.objects.filter(transaction_type='income'))
    expense = Transaction.objects.filter(transaction_type='expense').aggregate(total=Sum('amount'))['total'] or 0
    balance = income - expense

    # Group by month for income and expense separately
    monthly_income = Transaction.objects.filter(transaction_type='income') \
        .annotate(month=TruncMonth('date')) \
        .values('month') \
        .annotate(total=Sum('amount')) \
        .order_by('month')

    monthly_expense = Transaction.objects.filter(transaction_type='expense') \
        .annotate(month=TruncMonth('date')) \
        .values('month') \
        .annotate(total=Sum('amount')) \
        .order_by('month')

    # Format data
    months = []
    income_data = []
    expense_data = []

    all_months = {entry['month']: 0 for entry in monthly_income}
    all_months.update({entry['month']: 0 for entry in monthly_expense})

    for m in sorted(all_months.keys()):
        months.append(m.strftime('%b %Y'))
        income_total = next((i['total'] for i in monthly_income if i['month'] == m), 0)
        expense_total = next((e['total'] for e in monthly_expense if e['month'] == m), 0)
        income_data.append(income_total)
        expense_data.append(expense_total)

    return render(request, 'financeapp/dashboard.html', {
        'income': income,
        'expense': expense,
        'balance': balance,
        'months': json.dumps(months),
        'income_data': json.dumps(income_data),
        'expense_data': json.dumps(expense_data),
    })



def is_finance_user(user):
    return user.is_authenticated and getattr(user, 'is_finance_user', False)

@login_required
@user_passes_test(is_finance_user)
def add_transaction(request):
    categories = Category.objects.all()

    if request.method == 'POST':
        transaction_type = request.POST['transaction_type']
        amount = float(request.POST['amount'])
        category_id = request.POST['category']
        description = request.POST['description']
        date = request.POST['date']
        receipt = request.FILES.get('receipt')
        category = get_object_or_404(Category, id=category_id)

        # ✅ Validate fund only for expense
        if transaction_type == 'expense':
            if amount > category.remaining_fund:
                messages.error(request, f"❌ Not enough funds in '{category.name}'. Available: ₹{category.remaining_fund:.2f}")
                return render(request, 'financeapp/add_transaction.html', {
                    'categories': categories
                })

        # Save the transaction
        Transaction.objects.create(
            transaction_type=transaction_type,
            amount=amount,
            category=category,
            description=description,
            date=date,
            receipt=receipt
        )

        messages.success(request, "✅ Transaction added successfully!")
        return redirect('transaction_list')

    return render(request, 'financeapp/add_transaction.html', {'categories': categories})


@login_required
@user_passes_test(is_finance_user)
def transaction_list(request):
    transactions = Transaction.objects.all().order_by('-date')
    return render(request, 'financeapp/transaction_list.html', {'transactions': transactions})

@login_required
@user_passes_test(is_finance_user)
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Category added successfully!")
            return redirect('add_category')
    else:
        form = CategoryForm()

    categories = Category.objects.all()
    for cat in categories:
        income_total = Transaction.objects.filter(transaction_type='income', category=cat).aggregate(total=Sum('amount'))['total'] or 0
        expense_total = Transaction.objects.filter(transaction_type='expense', category=cat).aggregate(total=Sum('amount'))['total'] or 0
        cat.total_income = income_total
        cat.total_expense = expense_total
        cat.remaining_fund 

    return render(request, 'financeapp/add_category.html', {
        'form': form,
        'categories': categories
    })

@login_required
@user_passes_test(is_finance_user)
def view_categories(request):
    categories = Category.objects.all()

    # Annotate each category with total_expense and remaining
    for category in categories:
        category.total_expense = Transaction.objects.filter(transaction_type='expense', category=category).aggregate(total=Sum('amount'))['total'] or 0
        category.remaining_fund 
    return render(request, 'financeapp/view_categories.html', {'categories': categories})

@login_required
@user_passes_test(is_finance_user)
def itemized_expenses(request):
    expenses = Transaction.objects.filter(transaction_type='expense').order_by('-date')
    total_expense = sum(e.amount for e in expenses)
    return render(request, 'financeapp/itemized_expenses.html', {
        'expenses': expenses,
        'total_expense': total_expense
    })

@login_required
@user_passes_test(is_finance_user)
def transaction_log(request):
    logs = Transaction.objects.all().order_by('-date', '-id')  # most recent first
    return render(request, 'financeapp/logbook.html', {'logs': logs})





@csrf_exempt
def upload_excel_view(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        file_path = default_storage.save('tmp/' + excel_file.name, excel_file)

        try:
            # Header is at row index 2 (3rd row)
            df = pd.read_excel(default_storage.path(file_path), engine='xlrd', header=2)

            EXCLUDED_COLUMNS = ['id', 'index', '#', 's. no.', 's.no.', 'sr. no.', 'sr.no.']
            totals = {}
            mismatched_ids = []

            # Normalize column names
            cols = [str(col).strip().lower() for col in df.columns]

            # Check if both columns exist
            col_payable = next(
            (df.columns[i] for i, c in enumerate(cols) if 'payable' in c or 'grand total' in c),
            None
            )
            col_paid = next(
                (df.columns[i] for i, c in enumerate(cols) if 'paid' in c),
                None

            )

            # Proceed only if both columns are found
            if col_payable and col_paid:
                id_col = next((col for col in df.columns if str(col).strip().lower() == 'id'), None)

                for idx, row in df.iterrows():
                    if pd.notna(row[col_payable]) and pd.notna(row[col_paid]):
                        if float(row[col_payable]) != float(row[col_paid]):
                            if id_col and pd.notna(row[id_col]):
                                try:
                                    val = int(float(row[id_col]))
                                except:
                                    val = str(row[id_col]).strip()
                                mismatched_ids.append(str(val))
                            else:
                                mismatched_ids.append(f"Row {idx + 3}")  # +3 for header adjustment

            # Calculate totals for numeric columns except excluded
            for col in df.columns:
                col_lower = str(col).strip().lower()
                if (
                    pd.api.types.is_numeric_dtype(df[col]) and
                    col_lower not in EXCLUDED_COLUMNS and
                    not col_lower.startswith('unnamed')
                ):
                    totals[col] = float(df[col].sum())

            return JsonResponse({
                'totals': totals,
                'mismatched_ids': mismatched_ids
            })

        except Exception as e:
            return JsonResponse({'error': f'Failed to read Excel file: {str(e)}'}, status=400)

    return render(request, 'financeapp/upload_excel.html')


import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from django.http import HttpResponse

@csrf_exempt
def upload_excel(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        try:
            excel_file = request.FILES['excel_file']
            file_path = default_storage.save('tmp/' + excel_file.name, excel_file)

            # Read Excel with headers starting on row 3 (index 2)
            df = pd.read_excel(default_storage.path(file_path), header=2)

            subject_columns = [
                'DSC-I/DSE-I', 'DSC-II', 'DSC-III', 'DSE-II', 'DSE-III',
                'GE', 'SEC-I', 'SEC-II', 'AECC-I', 'AECC-II'
            ]

            subjects = pd.unique(df[subject_columns].values.ravel('K'))
            all_subjects_summary = {}

            for subject in subjects:
                if pd.notna(subject):
                    result = defaultdict(lambda: defaultdict(int))
                    for _, row in df.iterrows():
                        semester = row.get('Semester')
                        for col in subject_columns:
                            value = row.get(col)
                            if pd.notna(value) and str(value).strip().lower() == str(subject).strip().lower():
                                result[str(semester)][col] += 1
                    all_subjects_summary[str(subject).strip()] = result

            if request.GET.get('download') == '1':
                # 🔽 Excel download response
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Subject Summary"

                headers = ['Subject', 'Semester'] + subject_columns
                ws.append(headers)

                for subject, semesters in all_subjects_summary.items():
                    total_counts = defaultdict(int)

                    for semester, counts in semesters.items():
                        row = [subject, semester]
                        for col in subject_columns:
                            count = counts.get(col, 0)
                            total_counts[col] += count
                            row.append(count)
                        ws.append(row)

                    # Add total row
                    total_row = [subject, 'Total']
                    for col in subject_columns:
                        total_row.append(total_counts[col])
                    ws.append(total_row)

                # Make header bold
                for cell in ws[1]:
                    cell.font = Font(bold=True)

                response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                response['Content-Disposition'] = 'attachment; filename=subject_summary.xlsx'
                wb.save(response)
                return response

            # 🌐 JSON response for on-screen view
            clean_summary = {}

            for subject, semesters in all_subjects_summary.items():
                subject_data = {}
                total_counts = defaultdict(int)

                for semester, counts in semesters.items():
                    clean_counts = dict(counts)
                    subject_data[semester] = clean_counts

                    for k, v in clean_counts.items():
                        total_counts[k] += v

                subject_data['Total'] = dict(total_counts)
                clean_summary[subject] = subject_data

            return JsonResponse({'summary': clean_summary})

        except Exception as e:
            return JsonResponse({'error': str(e)})

    return render(request, 'financeapp/upload_subject.html')