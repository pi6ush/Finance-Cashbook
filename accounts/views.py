from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from .forms import LoginForm
def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    print("POST?", request.method)
    print("Form valid?", form.is_valid())
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('dashboard')  # Or name of your dashboard URL pattern

    return render(request, 'accounts/login.html', {'form': form})