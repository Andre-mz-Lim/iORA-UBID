from django.urls import path, include
from . import views
from views import authView

urlpatterns = [
    # Authentication URLs
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("create-account/", views.create_account_view, name="create_account"),
    
    # Main application URLs
    path("main/", views.main_page, name="main_page"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("profile/", views.profile_view, name="profile"),
    
    # Optional: Django's built-in auth URLs (for password reset, etc.)
    # path("accounts/", include("django.contrib.auth.urls")),
]