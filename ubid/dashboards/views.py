# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.urls import reverse
from functools import wraps
import secrets
from django.db import IntegrityError, transaction
from django.contrib.messages import get_messages
import logging
from django.urls import NoReverseMatch

logger = logging.getLogger(__name__)
MAX_RECENT = 5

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


def superuser_required(view_func):
    """Decorator to restrict access to superusers only (must be used with token_required)."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # token_required should be applied outer to ensure authentication/session check first
        if not getattr(request, 'user', None) or not request.user.is_superuser:
            messages.error(request, 'You do not have permission to access that page.')
            return redirect('main_page')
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
    """
    Login view with token generation and session management.
    Behavior: On GET, we clear stale messages unless the request has ?from=signup
    so that signup -> redirect(login) can still display the fresh success message once.
    """
    # When arriving via GET from other pages, clear leftover messages so stale ones
    # don't appear. Preserve messages when redirecting from signup (from=signup).
    if request.method == 'GET':
        if request.GET.get('from') != 'signup':
            # consume any previously stored messages (marks them used)
            list(get_messages(request))

    if request.method == 'POST':
        staff_id = request.POST.get('staff_id')
        password = request.POST.get('pw')

        logger.debug("Login attempt - Staff ID: %s", staff_id)

        # Validate input
        if not staff_id or not password:
            messages.error(request, 'Please provide both Staff ID and Password')
            return render(request, 'login.html')

        # Authenticate user using staff_id as username
        user = authenticate(request, username=staff_id, password=password)
        logger.debug("Authentication result: %s", user)

        if user is not None:
            # Login the user (creates session)
            auth_login(request, user)

            # rotate session key to mitigate session fixation
            try:
                request.session.cycle_key()
            except Exception:
                # older Django versions / rare backends might not support cycle_key
                logger.exception("session.cycle_key() failed; continuing without it")

            # Generate a unique token for additional security (optional)
            token = secrets.token_urlsafe(32)

            # Store token in session
            request.session['auth_token'] = token
            request.session['staff_id'] = staff_id

            # Set session expiry (1 hour)
            request.session.set_expiry(3600)

            request.session.modified = True

            logger.info("Login successful for %s", staff_id)
            messages.success(request, 'Login successful!')
            return redirect('main_page')
        else:
            messages.error(request, 'Invalid Staff ID or Password')
            return render(request, 'login.html')

    # GET fallthrough renders the login form
    return render(request, "login.html")


def logout(request):
    """Logout view to clear session"""
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully')
    return redirect('login')


@csrf_protect
def create_account(request):
    if request.method == 'POST':
        staff_id = request.POST.get('staff_id', '').strip()
        password = request.POST.get('pw', '')
        password_confirm = request.POST.get('pw_confirm', '')

        # Basic validation
        if not staff_id or not password or not password_confirm:
            messages.error(request, 'All fields are required.')
            return render(request, 'create_account.html')

        if password != password_confirm:
            messages.error(request, 'Passwords do not match. Please try again.')
            return render(request, 'create_account.html')

        # Check if the Staff ID already exists
        if User.objects.filter(username=staff_id).exists():
            messages.error(request, 'Staff ID already exists. Please choose another.')
            return render(request, 'create_account.html')

        try:
            with transaction.atomic():
                # Create the user
                User.objects.create_user(username=staff_id, password=password)

            # Success: show message once on the login page
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect(reverse('login'))  # Redirect to the login page

        except IntegrityError:
            logger.exception("IntegrityError while creating user %s", staff_id)
            messages.error(request, 'An account with that Staff ID already exists.')
            return render(request, 'create_account.html')

    # GET request (or fallthrough)
    return render(request, 'create_account.html')


def _add_recent_dashboard(request, name, url_name):
    recent = request.session.get("recent_dashboards", [])
    try:
        url = reverse(url_name)
    except NoReverseMatch:
        logger.warning("reverse() failed for url_name=%s", url_name)
        return

    recent = [d for d in recent if d.get("url") != url]
    recent.insert(0, {"name": name, "url": url})
    request.session["recent_dashboards"] = recent[:MAX_RECENT]
    request.session.modified = True


# ==================== Protected Views ====================

@token_required
def main_page(request):
    context = {
        'staff_id': request.session.get('staff_id'),
        'user': request.user,
        'recent_dashboards': request.session.get('recent_dashboards', []),
    }
    return render(request, "main_page.html", context)


@token_required
def erp_dashboard(request):
    _add_recent_dashboard(request, "ERP Dashboards", "erp")
    return render(request, 'erp.html')


@token_required
def crm_dashboard(request):
    _add_recent_dashboard(request, "CRM Dashboards", "crm")
    return render(request, 'crm.html')


@token_required
def dashboard3(request):
    _add_recent_dashboard(request, "Dashboard 3", "dashboard3")
    return render(request, 'dashboard3.html')


@token_required
def dashboard4(request):
    _add_recent_dashboard(request, "Dashboard 4", "dashboard4")
    return render(request, 'dashboard4.html')


@token_required
def dashboard5(request):
    _add_recent_dashboard(request, "Dashboard 5", "dashboard5")
    return render(request, 'dashboard5.html')


@token_required
def dashboard6(request):
    _add_recent_dashboard(request, "Dashboard 6", "dashboard6")
    return render(request, 'dashboard6.html')


@token_required
def dashboard7(request):
    _add_recent_dashboard(request, "Dashboard 7", "dashboard7")
    return render(request, 'dashboard7.html')


@token_required
def dashboard8(request):
    _add_recent_dashboard(request, "Dashboard 8", "dashboard8")
    return render(request, 'dashboard8.html')


@token_required
def profile(request):
    context = {
        'staff_id': request.session.get('staff_id'),
        'user': request.user
    }
    return render(request, 'profile.html', context)


# ==================== Account Management Views ====================
@token_required
def list_accounts(request):
    """List all user accounts with links to edit/delete."""
    users = User.objects.order_by('username').all()
    return render(request, 'accounts_list.html', {'users': users})


@token_required
@csrf_protect
def edit_account(request, user_id):
    """Edit user details; password change is optional."""
    user_obj = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        is_active = True if request.POST.get('is_active') == 'on' else False

        # Update basic fields
        user_obj.first_name = first_name
        user_obj.last_name = last_name
        user_obj.email = email
        user_obj.is_active = is_active

        # Update password if provided
        if password or password_confirm:
            if password != password_confirm:
                messages.error(request, 'Passwords do not match.')
                return render(request, 'edit_account.html', {'user_obj': user_obj})
            user_obj.set_password(password)

        user_obj.save()
        messages.success(request, 'Account updated successfully.')
        return redirect('accounts_list')

    return render(request, 'edit_account.html', {'user_obj': user_obj})


@token_required
@csrf_protect
def delete_account(request, user_id):
    """Show confirmation and delete the user on POST."""
    user_obj = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':
        username = user_obj.username
        user_obj.delete()
        messages.success(request, f'Account "{username}" deleted successfully.')
        return redirect('accounts_list')

    return render(request, 'confirm_delete.html', {'user_obj': user_obj})
