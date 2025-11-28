from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from functools import wraps
import secrets


# ==================== Custom Decorator ====================

def token_required(view_func):
    """Custom decorator to check both login and token"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page')
            return redirect('login')
        
        if 'auth_token' not in request.session:
            messages.error(request, 'Session expired. Please login again')
            return redirect('login')
        
        return view_func(request, *args, **kwargs)
    return wrapper


# ==================== Authentication Views ====================

def authView(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST or None)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, "registration/create_account.html", {"form": form})


@csrf_protect
def login(request):
    """Login view with token generation and session management"""
    if request.method == 'POST':
        staff_id = request.POST.get('staff_id')
        password = request.POST.get('pw')
        
        # Debug output
        print(f"Login attempt - Staff ID: {staff_id}")
        
        # Validate input
        if not staff_id or not password:
            messages.error(request, 'Please provide both Staff ID and Password')
            return render(request, 'login.html')
        
        # Authenticate user using staff_id as username
        user = authenticate(request, username=staff_id, password=password)
        
        print(f"Authentication result: {user}")
        
        if user is not None:
            # Login the user (creates session)
            auth_login(request, user)
            
            # Generate a unique token for additional security
            token = secrets.token_urlsafe(32)
            
            # Store token in session
            request.session['auth_token'] = token
            request.session['staff_id'] = staff_id
            
            # Set session expiry (1 hour)
            request.session.set_expiry(3600)
            
            print(f"Login successful! Token: {token[:10]}...")
            print(f"Session data: {dict(request.session.items())}")
            
            messages.success(request, 'Login successful!')
            return redirect('main_page')
        else:
            messages.error(request, 'Invalid Staff ID or Password')
            return render(request, 'login.html')
    
    return render(request, "login.html")


def logout(request):
    """Logout view to clear session"""
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully')
    return redirect('login')


def create_account(request):
    """Create new user account"""
    if request.method == 'POST':
        staff_id = request.POST.get('staff_id')
        password = request.POST.get('pw')
        password_confirm = request.POST.get('pw_confirm')
        email = request.POST.get('email', '')
        
        # Validation
        if not staff_id or not password:
            messages.error(request, 'Staff ID and Password are required')
            return render(request, 'create_account.html')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match')
            return render(request, 'create_account.html')
        
        if User.objects.filter(username=staff_id).exists():
            messages.error(request, 'Staff ID already exists')
            return render(request, 'create_account.html')
        
        # Create user
        try:
            user = User.objects.create_user(
                username=staff_id,
                password=password,
                email=email
            )
            
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
            return render(request, 'create_account.html')
    
    return render(request, "create_account.html")


# ==================== Protected Views ====================

@token_required
def main_page(request):
    """Main page view - protected"""
    # Debug: Print session info
    print(f"User authenticated: {request.user.is_authenticated}")
    print(f"Session token exists: {'auth_token' in request.session}")
    print(f"Staff ID: {request.session.get('staff_id')}")
    
    context = {
        'staff_id': request.session.get('staff_id'),
        'user': request.user
    }
    return render(request, "main_page.html", context)


@token_required
def erp_dashboard(request):
    return render(request, 'erp.html')


@token_required
def crm_dashboard(request):
    return render(request, 'crm.html')


@token_required
def dashboard3(request):
    return render(request, 'dashboard3.html')


@token_required
def dashboard4(request):
    return render(request, 'dashboard4.html')


@token_required
def dashboard5(request):
    return render(request, 'dashboard5.html')


@token_required
def dashboard6(request):
    return render(request, 'dashboard6.html')


@token_required
def dashboard7(request):
    return render(request, 'dashboard7.html')

def dashboard8(request):
    return render(request, 'dashboard8.html')

def profile(request):
    context = {
        'staff_id': request.session.get('staff_id'),
        'user': request.user
    }
    return render(request, 'profile.html', context)