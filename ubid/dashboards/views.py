from django.shortcuts import render
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required

def authView(request):
    if request.method =="POST":
        form = UserCreationForm(request.POST or None)
        if form.is_valid():
            form.save()
        else:
            form = UserCreationForm()
    return render(request, "registration/create_account.html",{"form":form})
    

@login_required
def main_page(request):
    return render(request, "main_page.html",{})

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

def profile(request):
    return render(request, 'profile.html')
    


#def
 