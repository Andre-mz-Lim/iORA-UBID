from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

def main_page(request):
    return render(request, "main_page.html")

def login(request):
    return render(request, "login.html")

def create_account(request):
    return render(request, "create_account.html")

def erp_dashboard(request):
    return render(request, 'erp.html')

def crm_dashboard(request):
    return render(request, 'crm.html')

def dashboard3(request):
    return render(request, 'dashboard3.html')

def dashboard4(request):
    return render(request, 'dashboard4.html')

def dashboard5(request):
    return render(request, 'dashboard5.html')

def dashboard6(request):
    return render(request, 'dashboard6.html')

def dashboard7(request):
    return render(request, 'dashboard7.html')

def dashboard8(request):
    return render(request, 'dashboard8.html')

def profile(request):
    return render(request, 'profile.html')
    
#def
 