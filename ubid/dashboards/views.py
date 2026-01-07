from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.urls import reverse, NoReverseMatch
from functools import wraps
import secrets
from django.db import IntegrityError, transaction
import logging
import re
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.core.paginator import Paginator
import uuid, boto3
from django.conf import settings
from botocore.exceptions import ClientError
import os

import pandas as pd
import json
from .services import list_dashboard_files, load_excel_from_key

logger = logging.getLogger(__name__)
User = get_user_model()
MAX_RECENT = 5

s3 = boto3.client("s3", region_name=settings.AWS_S3_REGION_NAME)

DASHBOARD_FOLDER_MAP = {
    "dashboard1": "dashboard 1/",  # match exact folder names in S3
    "dashboard2": "dashboard 2/",
    "dashboard3": "dashboard 3/",
    "dashboard4": "dashboard 4/",
    "dashboard5": "dashboard 5/",
    "dashboard6": "dashboard 6/",
    "dashboard7": "dashboard 7/",
    "dashboard8": "dashboard 8/",
}
# ==================== Helper Functions ====================

def clear_messages(request):
    """Clear all messages from the request."""
    storage = messages.get_messages(request)
    storage.used = True


def validate_password_strength(password: str, user=None):
    """
    Enforce password policy:
    - 12–16 chars
    - at least 1 uppercase
    - at least 1 lowercase
    - at least 1 digit
    - at least 1 symbol
    Also runs Django's configured AUTH_PASSWORD_VALIDATORS.
    Returns: (is_valid: bool, errors: list[str])
    """
    errors = []

    if not password:
        return False, ["Password cannot be empty."]

    if len(password) < 8 or len(password) > 16:
        errors.append("Password must be 8–16 characters long.")

    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least 1 uppercase letter (A–Z).")

    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least 1 lowercase letter (a–z).")

    if not re.search(r"\d", password):
        errors.append("Password must contain at least 1 number (0–9).")

    # symbol = any character not letter or digit
    if not re.search(r"[^A-Za-z0-9]", password):
        errors.append("Password must contain at least 1 symbol (e.g. !@#$%).")

    # Django built-in validators from settings.py
    try:
        validate_password(password, user=user)
    except ValidationError as e:
        errors.extend(e.messages)

    return (len(errors) == 0), errors


# ==================== decorator ====================

def token_required(required_role=None):
    """
    Custom decorator to check:
    - user is authenticated
    - session has auth_token
    - optional role match on request.user.role
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            if 'auth_token' not in request.session:
                messages.error(request, 'Session expired. Please login again')
                return redirect('login')

            if required_role is not None:
                user_role = getattr(request.user, "role", None)
                if user_role != required_role:
                    messages.error(request, 'You do not have permission to access this page')
                    return redirect('main_page')

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# ==================== authentication ====================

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
    if request.method == 'GET':
        if request.GET.get('from') != 'signup':
            clear_messages(request)

    if request.method == 'POST':
        staff_id = request.POST.get('staff_id')
        password = request.POST.get('pw')

        logger.debug("Login attempt - Staff ID: %s", staff_id)

        if not staff_id or not password:
            messages.error(request, 'Please provide both Staff ID and Password')
            return render(request, 'login.html')

        user = authenticate(request, username=staff_id, password=password)
        logger.debug("Authentication result: %s", user)

        if user is not None:
            auth_login(request, user)

            token = secrets.token_urlsafe(32)
            request.session['auth_token'] = token
            request.session['staff_id'] = staff_id
            request.session.set_expiry(3600)
            request.session.modified = True

            logger.info("Login successful for %s", staff_id)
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


@csrf_protect
def create_account(request):
    if request.method == 'GET':
        clear_messages(request)

    if request.method == 'POST':
        staff_id = request.POST.get('staff_id', '').strip()
        password = request.POST.get('pw', '')
        password_confirm = request.POST.get('pw_confirm', '')

        if not staff_id or not password or not password_confirm:
            messages.error(request, 'All fields are required.')
            return render(request, 'create_account.html')

        if password != password_confirm:
            messages.error(request, 'Passwords do not match. Please try again.')
            return render(request, 'create_account.html')

        #enforce password strength here
        is_valid, pw_errors = validate_password_strength(password)
        if not is_valid:
            for err in pw_errors:
                messages.error(request, err)
            return render(request, 'create_account.html')

        existing_user = User.objects.filter(username=staff_id).first()
        if existing_user:
            logger.error(f"User already exists: ID={existing_user.id}, username={existing_user.username}")
            messages.error(request, f'Staff ID {staff_id} already exists. Please choose another.')
            return render(request, 'create_account.html')

        try:
            with transaction.atomic():
                new_user = User.objects.create_user(username=staff_id, password=password)
                logger.info(f"Successfully created user: ID={new_user.id}, username={new_user.username}")

            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect(reverse('login'))

        except IntegrityError as e:
            logger.exception(f"IntegrityError while creating user {staff_id}: {str(e)}")
            messages.error(request, 'An account with that Staff ID already exists.')
            return render(request, 'create_account.html')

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

# ==================== Dashboard transformers ====================

def _transform_inventory_turnover(df):
    """
    Dashboard 3 – Inventory Turnover.

    Excel must contain columns that normalize to:
      - period
      - cogs
      - beginning_inventory
      - ending_inventory
    """

    # Normalize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    required = ["period", "cogs", "beginning_inventory", "ending_inventory"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in Excel: {', '.join(missing)}")

    # Calculate metrics
    df["average_inventory"] = (df["beginning_inventory"] + df["ending_inventory"]) / 2
    df["inventory_turnover"] = df["cogs"] / df["average_inventory"]
    
    # Handle division by zero or inf values
    df["inventory_turnover"] = df["inventory_turnover"].replace([float('inf'), float('-inf')], 0)

    labels = df["period"].astype(str).tolist()
    columns = list(df.columns)
    
    # Convert DataFrame to list of lists with proper type conversion
    rows = []
    for _, row in df.iterrows():
        rows.append([
            str(val) if pd.isna(val) else (float(val) if isinstance(val, (int, float)) else str(val))
            for val in row[columns]
        ])

    return {
        "labels": labels,
        "chart_type": "bar",
        "datasets": [
            {
                "label": "Inventory Turnover (times)",
                "data": df["inventory_turnover"].round(2).fillna(0).tolist(),
            },
            {
                "label": "Average Inventory",
                "data": df["average_inventory"].round(2).fillna(0).tolist(),
                "type": "line",
                "yAxisID": "y1",
            },
        ],
        "rows": rows,
        "columns": columns,
    }


def _transform_financial_health(df_dict, selected_year='all', selected_months='12'):
    """
    Dashboard 1 – Financial Health.
    
    Excel must contain two sheets:
      - 'Net Profit Margin' with columns: Year, Month, Revenue, Net Profit, Margin %
      - 'Customer Acquisition Cost' with columns: Year, Month, Marketing Spend, New Customers, CAC
    
    Args:
        df_dict: Dictionary of dataframes (one per sheet)
        selected_year: Filter by year ('all' or specific year)
        selected_months: Number of recent months to show ('all', '6', or '12')
    """
    
    if not isinstance(df_dict, dict):
        raise ValueError("Expected Excel file with multiple sheets")
    
    if 'Net Profit Margin' not in df_dict:
        raise ValueError("Excel file is missing 'Net Profit Margin' sheet")
    
    if 'Customer Acquisition Cost' not in df_dict:
        raise ValueError("Excel file is missing 'Customer Acquisition Cost' sheet")
    
    df_net_profit = df_dict['Net Profit Margin'].copy()
    df_cac = df_dict['Customer Acquisition Cost'].copy()
    
    # Normalize column names
    df_net_profit.columns = df_net_profit.columns.str.strip()
    df_cac.columns = df_cac.columns.str.strip()
    
    # Convert to list of dicts for easier filtering
    net_profit_data = df_net_profit.to_dict('records')
    cac_data = df_cac.to_dict('records')
    
    # Get available years
    all_years = sorted(set(row.get('Year') for row in net_profit_data if row.get('Year')), reverse=True)
    
    # Apply year filter if not 'all'
    if selected_year != 'all':
        try:
            year_int = int(selected_year)
            net_profit_data = [row for row in net_profit_data if row.get('Year') == year_int]
            cac_data = [row for row in cac_data if row.get('Year') == year_int]
        except (ValueError, TypeError):
            pass  # Invalid year, show all data
    
    # Apply months filter if not 'all'
    if selected_months != 'all':
        try:
            months_int = int(selected_months)
            net_profit_data = net_profit_data[-months_int:] if len(net_profit_data) > months_int else net_profit_data
            cac_data = cac_data[-months_int:] if len(cac_data) > months_int else cac_data
        except (ValueError, TypeError):
            pass  # Invalid months value, show all data
    
    # Prepare months labels
    months = [str(row.get('Month', '')) for row in net_profit_data]
    
    # Calculate KPIs
    kpis = {}
    if net_profit_data and cac_data:
        current_np = net_profit_data[-1]
        previous_np = net_profit_data[-2] if len(net_profit_data) > 1 else None
        current_cac_row = cac_data[-1]
        previous_cac_row = cac_data[-2] if len(cac_data) > 1 else None
        
        # Revenue KPI
        kpis['current_revenue'] = f"${current_np.get('Revenue', 0):,.0f}"
        if previous_np and previous_np.get('Revenue', 0) > 0:
            rev_change = ((current_np.get('Revenue', 0) - previous_np.get('Revenue', 0)) / previous_np.get('Revenue', 1) * 100)
            kpis['revenue_change'] = f"{'↑' if rev_change > 0 else '↓'} {abs(rev_change):.1f}% vs last month"
            kpis['revenue_change_color'] = '#4caf50' if rev_change > 0 else '#f44336'
        else:
            kpis['revenue_change'] = "-"
            kpis['revenue_change_color'] = '#6b7280'
        
        # Margin KPI
        kpis['current_margin'] = f"{current_np.get('Margin %', 0):.1f}%"
        if previous_np:
            margin_change = current_np.get('Margin %', 0) - previous_np.get('Margin %', 0)
            kpis['margin_change'] = f"{'↑' if margin_change > 0 else '↓'} {abs(margin_change):.1f}% vs last month"
            kpis['margin_change_color'] = '#4caf50' if margin_change > 0 else '#f44336'
        else:
            kpis['margin_change'] = "-"
            kpis['margin_change_color'] = '#6b7280'
        
        # CAC KPI
        kpis['current_cac'] = f"${current_cac_row.get('CAC', 0):.2f}"
        if previous_cac_row and previous_cac_row.get('CAC', 0) > 0:
            cac_change = ((current_cac_row.get('CAC', 0) - previous_cac_row.get('CAC', 0)) / previous_cac_row.get('CAC', 1) * 100)
            kpis['cac_change'] = f"{'↓' if cac_change < 0 else '↑'} {abs(cac_change):.1f}% vs last month"
            kpis['cac_change_color'] = '#4caf50' if cac_change < 0 else '#f44336'
        else:
            kpis['cac_change'] = "-"
            kpis['cac_change_color'] = '#6b7280'
        
        # Customers KPI
        kpis['current_customers'] = f"{current_cac_row.get('New Customers', 0):,.0f}"
        if previous_cac_row and previous_cac_row.get('New Customers', 0) > 0:
            cust_change = ((current_cac_row.get('New Customers', 0) - previous_cac_row.get('New Customers', 0)) / previous_cac_row.get('New Customers', 1) * 100)
            kpis['customers_change'] = f"{'↑' if cust_change > 0 else '↓'} {abs(cust_change):.1f}% vs last month"
            kpis['customers_change_color'] = '#4caf50' if cust_change > 0 else '#f44336'
        else:
            kpis['customers_change'] = "-"
            kpis['customers_change_color'] = '#6b7280'
    
    return {
        'available_years': all_years,
        'selected_year': selected_year,
        'selected_months': selected_months,
        'revenue_labels': months,
        'revenue_datasets': [
            {
                'label': 'Revenue',
                'data': [float(row.get('Revenue', 0)) for row in net_profit_data],
                'borderColor': 'rgb(102, 126, 234)',
                'backgroundColor': 'rgba(102, 126, 234, 0.1)',
                'tension': 0.4,
                'fill': True,
                'borderWidth': 3
            },
            {
                'label': 'Net Profit',
                'data': [float(row.get('Net Profit', 0)) for row in net_profit_data],
                'borderColor': 'rgb(75, 192, 192)',
                'backgroundColor': 'rgba(75, 192, 192, 0.1)',
                'tension': 0.4,
                'fill': True,
                'borderWidth': 3
            }
        ],
        'margin_labels': months,
        'margin_data': [float(row.get('Margin %', 0)) for row in net_profit_data],
        'cac_labels': months,
        'cac_chart_data': [float(row.get('CAC', 0)) for row in cac_data],
        'net_profit_columns': list(df_net_profit.columns),
        'net_profit_rows': [[str(val) if pd.isna(val) else val for val in row.values()] for row in net_profit_data],
        'cac_columns': list(df_cac.columns),
        'cac_rows': [[str(val) if pd.isna(val) else val for val in row.values()] for row in cac_data],
        **kpis
    }

def _transform_cost_productivity(df):
    """
    Dashboard 5 – Cost & Productivity.
    Excel must contain columns that normalize to:
      - department
      - period (or year + month)
      - total_salaries
      - total_revenue
    """
    # Normalize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )
    
    # Flexible column mapping
    column_mapping = {}
    for col in df.columns:
        if col in ['department', 'dept', 'division', 'team']:
            column_mapping[col] = 'department'
        elif col in ['period', 'time_period', 'date']:
            column_mapping[col] = 'period'
        elif col in ['total_salaries', 'salaries', 'salary', 'total_salary', 'payroll']:
            column_mapping[col] = 'total_salaries'
        elif col in ['total_revenue', 'revenue', 'sales', 'total_sales']:
            column_mapping[col] = 'total_revenue'
    
    df = df.rename(columns=column_mapping)
    
    # Check if we have 'period' column, if not but have 'year' and 'month', create it
    if 'period' not in df.columns and 'year' in df.columns and 'month' in df.columns:
        df['period'] = df['month'].astype(str) + ' ' + df['year'].astype(str)
    
    required = ["department", "period", "total_salaries", "total_revenue"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        existing_cols = list(df.columns)
        raise ValueError(
            f"Missing required columns: {', '.join(missing)}. "
            f"Found columns: {', '.join(existing_cols)}. "
            f"Please ensure your Excel has: Department, Period (or Year + Month), Total Salaries, Total Revenue"
        )
    
    # Calculate metrics
    df["revenue_per_dollar"] = df["total_revenue"] / df["total_salaries"]
    df["labor_cost_percent"] = (df["total_salaries"] / df["total_revenue"]) * 100
    
    # Handle division by zero or inf values
    df["revenue_per_dollar"] = df["revenue_per_dollar"].replace([float('inf'), float('-inf')], 0)
    df["labor_cost_percent"] = df["labor_cost_percent"].replace([float('inf'), float('-inf')], 0)
    
    # Get unique departments and periods for charts
    departments = df["department"].unique().tolist()
    periods = df["period"].astype(str).unique().tolist()
    
    columns = list(df.columns)
    
    # Create display-friendly column names
    display_columns = [col.replace("_", " ").title() for col in columns]
    
    # Convert DataFrame to list of lists
    rows = []
    for _, row in df.iterrows():
        rows.append([
            str(val) if pd.isna(val) else (float(val) if isinstance(val, (int, float)) else str(val))
            for val in row[columns]
        ])
    
    # Prepare data for multiple chart types
    # 1. Revenue per Dollar by Department (latest period)
    latest_period = df["period"].max()
    latest_data = df[df["period"] == latest_period]
    
    # 2. Labor Cost % by Department (latest period)
    labor_cost_data = latest_data.groupby("department")["labor_cost_percent"].mean().round(2)
    
    # 3. Revenue vs Salaries by Department (latest period)
    dept_summary = latest_data.groupby("department").agg({
        "total_revenue": "sum",
        "total_salaries": "sum"
    }).reset_index()
    
    return {
        "departments": departments,
        "periods": periods,
        "latest_period": str(latest_period),
        
        # Chart 1: Revenue per Dollar Spent
        "revenue_per_dollar_labels": latest_data["department"].tolist(),
        "revenue_per_dollar_data": latest_data["revenue_per_dollar"].round(2).tolist(),
        
        # Chart 2: Labor Cost %
        "labor_cost_labels": labor_cost_data.index.tolist(),
        "labor_cost_data": labor_cost_data.tolist(),
        
        # Chart 3: Revenue vs Salaries Comparison
        "dept_labels": dept_summary["department"].tolist(),
        "dept_revenue": dept_summary["total_revenue"].round(2).tolist(),
        "dept_salaries": dept_summary["total_salaries"].round(2).tolist(),
        
        "rows": rows,
        "columns": display_columns,
    }
    
def _transform_sales_productivity(df):
    """
    Dashboard 7 – Sales Productivity & Efficiency (with Heatmaps)
    
    Excel must contain columns:
      - Date, Outlet_ID, Outlet_Name, Square_Feet, Employee_Count, 
        Total_Sales, Transaction_Count, Operating_Days
    """
    import pandas as pd
    
    # Normalize column names
    df.columns = df.columns.str.strip().str.replace(' ', '_')
    
    required_cols = ['Date', 'Outlet_ID', 'Outlet_Name', 'Square_Feet', 
                     'Employee_Count', 'Total_Sales', 'Transaction_Count', 'Operating_Days']
    
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    
    # Calculate efficiency metrics
    df['Sales_per_SqFt'] = df['Total_Sales'] / df['Square_Feet']
    df['Sales_per_Employee'] = df['Total_Sales'] / df['Employee_Count']
    df['Avg_Txn_per_Day'] = df['Transaction_Count'] / df['Operating_Days']
    
    # Handle division by zero
    df['Sales_per_SqFt'] = df['Sales_per_SqFt'].replace([float('inf'), float('-inf')], 0)
    df['Sales_per_Employee'] = df['Sales_per_Employee'].replace([float('inf'), float('-inf')], 0)
    df['Avg_Txn_per_Day'] = df['Avg_Txn_per_Day'].replace([float('inf'), float('-inf')], 0)
    
    # Convert Date to datetime and extract period
    df['Date'] = pd.to_datetime(df['Date'])
    df['Period'] = df['Date'].dt.strftime('%Y-%m')
    
    # Get unique outlets and periods
    outlets = sorted(df['Outlet_Name'].unique().tolist())
    periods = sorted(df['Period'].unique().tolist())
    
    # Create heatmap data for Sales per Sq Ft
    sales_sqft_matrix = []
    for outlet in outlets:
        row_data = []
        for period in periods:
            value = df[(df['Outlet_Name'] == outlet) & (df['Period'] == period)]['Sales_per_SqFt'].values
            row_data.append(round(float(value[0]), 2) if len(value) > 0 else 0)
        sales_sqft_matrix.append(row_data)
    
    # Create heatmap data for Sales per Employee
    sales_employee_matrix = []
    for outlet in outlets:
        row_data = []
        for period in periods:
            value = df[(df['Outlet_Name'] == outlet) & (df['Period'] == period)]['Sales_per_Employee'].values
            row_data.append(round(float(value[0]), 2) if len(value) > 0 else 0)
        sales_employee_matrix.append(row_data)
    
    # Aggregate by outlet for avg transactions chart (still a bar chart)
    outlet_summary = df.groupby('Outlet_Name').agg({
        'Total_Sales': 'sum',
        'Square_Feet': 'first',
        'Employee_Count': 'first',
        'Transaction_Count': 'sum',
        'Operating_Days': 'sum'
    }).reset_index()
    
    outlet_summary['Avg_Txn_per_Day'] = outlet_summary['Transaction_Count'] / outlet_summary['Operating_Days']
    outlet_summary = outlet_summary.sort_values('Avg_Txn_per_Day', ascending=False)
    
    # Calculate company-wide KPIs
    total_sales = df['Total_Sales'].sum()
    total_sqft = df['Square_Feet'].sum()
    total_employees = df['Employee_Count'].sum()
    total_transactions = df['Transaction_Count'].sum()
    total_operating_days = df['Operating_Days'].sum()
    
    avg_sales_per_sqft = total_sales / total_sqft if total_sqft > 0 else 0
    avg_sales_per_employee = total_sales / total_employees if total_employees > 0 else 0
    avg_txn_per_day = total_transactions / total_operating_days if total_operating_days > 0 else 0
    
    # Find top performer
    top_outlet_sqft = outlets[0] if outlets else "N/A"
    if len(sales_sqft_matrix) > 0:
        avg_by_outlet = [sum(row) / len(row) for row in sales_sqft_matrix]
        top_idx = avg_by_outlet.index(max(avg_by_outlet))
        top_outlet_sqft = outlets[top_idx]
    
    # Monthly totals for trend chart
    monthly_data = df.groupby('Period').agg({
        'Total_Sales': 'sum',
        'Transaction_Count': 'sum'
    }).reset_index()
    
    return {
        # Heatmap data
        'heatmap_outlets': outlets,
        'heatmap_periods': periods,
        'sales_sqft_matrix': sales_sqft_matrix,
        'sales_employee_matrix': sales_employee_matrix,
        
        # Bar chart data (for Avg Transactions)
        'outlet_labels': outlet_summary['Outlet_Name'].tolist(),
        'avg_txn_per_day_data': outlet_summary['Avg_Txn_per_Day'].round(2).tolist(),
        
        # Time series data
        'monthly_labels': monthly_data['Period'].tolist(),
        'monthly_sales': monthly_data['Total_Sales'].tolist(),
        'monthly_transactions': monthly_data['Transaction_Count'].tolist(),
        
        # KPI Cards
        'total_sales': f"${total_sales:,.0f}",
        'avg_sales_per_sqft': f"${avg_sales_per_sqft:.2f}",
        'avg_sales_per_employee': f"${avg_sales_per_employee:,.0f}",
        'avg_txn_per_day': f"{avg_txn_per_day:.1f}",
        'top_performer': top_outlet_sqft,
        'total_outlets': len(outlets),
        
        # Table data (summary by outlet - average across all periods)
        'columns': ['Outlet', 'Avg Sales/SqFt', 'Avg Sales/Employee', 'Avg Txn/Day'],
        'rows': [
            [
                outlets[i],
                f"${sum(sales_sqft_matrix[i]) / len(sales_sqft_matrix[i]):.2f}" if len(sales_sqft_matrix[i]) > 0 else "$0.00",
                f"${sum(sales_employee_matrix[i]) / len(sales_employee_matrix[i]):.2f}" if len(sales_employee_matrix[i]) > 0 else "$0.00",
                f"{outlet_summary[outlet_summary['Outlet_Name'] == outlets[i]]['Avg_Txn_per_Day'].values[0]:.1f}" if len(outlet_summary[outlet_summary['Outlet_Name'] == outlets[i]]) > 0 else "0.0"
            ]
            for i in range(len(outlets))
        ],
        
        # Detail table (all original data)
        'detail_columns': list(df.columns),
        'detail_rows': [
            [
                str(val) if pd.isna(val) else (
                    val.strftime('%Y-%m-%d') if isinstance(val, pd.Timestamp) else
                    f"${val:,.0f}" if col in ['Total_Sales'] else
                    f"{val:.2f}" if col in ['Sales_per_SqFt', 'Sales_per_Employee', 'Avg_Txn_per_Day'] else
                    val
                )
                for col, val in zip(df.columns, row)
            ]
            for row in df.values
        ]
    }

# Register transforms AFTER all functions are defined
DASHBOARD_TRANSFORMS = {
    "dashboard1": _transform_financial_health,
    "dashboard3": _transform_inventory_turnover,
    "dashboard5": _transform_cost_productivity,
    "dashboard7": _transform_sales_productivity,
    # later: add other dashboards here
}


# ==================== Generic dashboard view ====================

@token_required()
def generic_dashboard(request, dashboard_key, template_name):
    """
    Shared logic for dashboards
    """
    files = list_dashboard_files(dashboard_key)
    if not files:
        return render(
            request,
            template_name,
            {
                "has_data": False,
                "files": [],
                "dashboard_key": dashboard_key,
            },
        )

    selected_key = request.GET.get("file") or files[0]["key"]
    valid_keys = {f["key"] for f in files}
    if selected_key not in valid_keys:
        messages.warning(
            request, "Selected dataset not found; showing latest instead."
        )
        selected_key = files[0]["key"]

    # Get filter parameters for dashboard1
    selected_year = request.GET.get('year', 'all')
    selected_months = request.GET.get('months', '12')

    try:
        # Load Excel - check if transform needs multiple sheets
        transform = DASHBOARD_TRANSFORMS[dashboard_key]
        
        # Dashboard 1 needs all sheets, others need default sheet
        if dashboard_key == "dashboard1":
            df = load_excel_from_key(selected_key, sheet_name=None)  # Load all sheets
            data_context = transform(df, selected_year=selected_year, selected_months=selected_months)
        else:
            df = load_excel_from_key(selected_key)  # Load default sheet
            data_context = transform(df)
        
        # JSON serialize datasets for safe template rendering
        if 'datasets' in data_context:
            data_context['datasets'] = json.dumps(data_context['datasets'])
        
        # JSON serialize revenue_datasets for dashboard1
        if 'revenue_datasets' in data_context:
            data_context['revenue_datasets'] = json.dumps(data_context['revenue_datasets'])
        
    except ValueError as e:
        messages.error(request, f"Dashboard error: {e}")
        return render(
            request,
            template_name,
            {
                "has_data": False,
                "files": files,
                "selected_key": selected_key,
                "dashboard_key": dashboard_key,
            },
        )
    except Exception as e:
        logger.exception(f"Unexpected error loading dashboard {dashboard_key}: {e}")
        messages.error(request, f"Error loading data: {str(e)}")
        return render(
            request,
            template_name,
            {
                "has_data": False,
                "files": files,
                "selected_key": selected_key,
                "dashboard_key": dashboard_key,
            },
        )

    context = {
        "has_data": True,
        "files": files,
        "selected_key": selected_key,
        "dashboard_key": dashboard_key,
        **data_context,
    }
    return render(request, template_name, context)


# ==================== Protected Views ====================

@token_required()
def main_page(request):
    if request.method == 'GET':
        clear_messages(request)

    context = {
        'staff_id': request.session.get('staff_id'),
        'user': request.user,
        'recent_dashboards': request.session.get('recent_dashboards', []),
    }
    return render(request, "main_page.html", context)


@token_required()
def dashboard1(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 1", "dashboard1")
    return generic_dashboard(request, "dashboard1", 'dashboard1.html') 


@token_required()
def dashboard2(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 2", "dashboard2")
    return render(request, 'dashboard2.html')


@token_required()
def dashboard3(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 3", "dashboard3")
    return generic_dashboard(request, "dashboard3", "dashboard3.html")



@token_required()
def dashboard4(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 4", "dashboard4")
    return render(request, 'dashboard4.html')


@token_required()
def dashboard5(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 5", "dashboard5")
    return generic_dashboard(request, "dashboard5", 'dashboard5.html')


@token_required()
def dashboard6(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 6", "dashboard6")
    return render(request, 'dashboard6.html')


@token_required()
def dashboard7(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 7", "dashboard7")
    return generic_dashboard(request, "dashboard7", 'dashboard7.html')


@token_required()
def dashboard8(request):
    clear_messages(request)
    _add_recent_dashboard(request, "Dashboard 8", "dashboard8")
    return render(request, 'dashboard8.html')


@token_required()
@csrf_protect
def profile(request):
    """Display and update user profile."""
    user = request.user

    if request.method == 'GET':
        clear_messages(request)

    if request.method == 'POST':
        # If this is an avatar-only upload (from the small avatar form), handle and return early
        avatar_file = request.FILES.get('avatar')
        if avatar_file and len(request.POST) == 0:
            # validate file type
            content_type = avatar_file.content_type
            if content_type not in ['image/jpeg', 'image/png']:
                messages.error(request, 'Only JPEG and PNG images are allowed for profile picture.')
                context = {'staff_id': request.session.get('staff_id'), 'user': user}
                return render(request, 'profile.html', context)

            user.avatar = avatar_file
            user.save()
            messages.success(request, 'Profile picture updated successfully!')
            return redirect('profile')

        # Otherwise this is the main profile form; update only fields present in POST
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        contact = request.POST.get('contact')
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('confirm_password', '')
        address = request.POST.get('address')

        if first_name is not None:
            user.first_name = first_name.strip()
        if last_name is not None:
            user.last_name = last_name.strip()
        if email is not None:
            user.email = email.strip()
        if contact is not None:
            user.contact = contact.strip()
        if address is not None:
            user.address = address.strip()

        # Also handle avatar if submitted together with main form
        avatar_file = request.FILES.get('avatar')
        if avatar_file:
            content_type = avatar_file.content_type
            if content_type not in ['image/jpeg', 'image/png']:
                messages.error(request, 'Only JPEG and PNG images are allowed for profile picture.')
                context = {'staff_id': request.session.get('staff_id'), 'user': user}
                return render(request, 'profile.html', context)
            user.avatar = avatar_file

        if password or password_confirm:
            if password != password_confirm:
                messages.error(request, 'Passwords do not match.')
                context = {'staff_id': request.session.get('staff_id'), 'user': user}
                return render(request, 'profile.html', context)

            #enforce password strength here
            is_valid, pw_errors = validate_password_strength(password, user=user)
            if not is_valid:
                for err in pw_errors:
                    messages.error(request, err)
                context = {'staff_id': request.session.get('staff_id'), 'user': user}
                return render(request, 'profile.html', context)

            user.set_password(password)
            auth_login(request, user)

        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    context = {
        'staff_id': request.session.get('staff_id'),
        'user': user
    }
    return render(request, 'profile.html', context)


# ==================== Account Management Views ====================

@token_required(required_role='admin')
def list_accounts(request):
    """List all user accounts with links to edit/delete."""
    if 'search' not in request.GET:
        clear_messages(request)

    search_query = request.GET.get('search', '').strip()
    sort_query = request.GET.get('sorting', '').strip()
    sort_order = request.GET.get('order', 'asc').strip()
    role = request.GET.get('role', '').strip()
    page_number = request.GET.get('page', 1)

    users = User.objects.all()

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query)|
            Q(first_name__icontains=search_query)|
            Q(last_name__icontains=search_query)|
            Q(email__icontains=search_query)
        )


    if sort_query:
        order_prefix = '-' if sort_order == 'desc' else ''
        users = users.order_by(f'{order_prefix}{sort_query}')
    else:
        users = users.order_by('username')


    #Pagination
    paginator = Paginator(users, 5)  # Show x users per page
    page_obj = paginator.get_page(page_number)

    return render(request, 'accounts_list.html', {
        'users': page_obj,
        'search_query': search_query,
        'sort_query': sort_query,
        'sort_order': sort_order,
        'role': role,
        'page_obj': page_obj,
    })


@token_required(required_role='admin')
@csrf_protect
def edit_account(request, user_id):
    """Edit user details; password change is optional."""
    user_obj = get_object_or_404(User, pk=user_id)

    if request.method == 'GET':
        clear_messages(request)

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        role = request.POST.get('role', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        is_active = True if request.POST.get('is_active') == 'on' else False

        user_obj.first_name = first_name
        user_obj.last_name = last_name
        user_obj.email = email
        setattr(user_obj, 'role', role)
        user_obj.is_active = is_active

        if password or password_confirm:
            if password != password_confirm:
                messages.error(request, 'Passwords do not match.')
                return render(request, 'edit_account.html', {'user_obj': user_obj})

            #enforce password strength here
            is_valid, pw_errors = validate_password_strength(password, user=user_obj)
            if not is_valid:
                for err in pw_errors:
                    messages.error(request, err)
                return render(request, 'edit_account.html', {'user_obj': user_obj})

            user_obj.set_password(password)

        user_obj.save()
        messages.success(request, 'Account updated successfully.')
        return redirect('accounts_list')

    return render(request, 'edit_account.html', {'user_obj': user_obj})


@token_required(required_role='admin')
@csrf_protect
def delete_account(request, user_id):
    """Show confirmation and delete the user on POST."""
    user_obj = get_object_or_404(User, pk=user_id)

    if request.method == 'GET':
        clear_messages(request)

    if request.method == 'POST':
        username = user_obj.username
        user_obj.delete()
        messages.success(request, f'Account "{username}" deleted successfully.')
        return redirect('accounts_list')

    return render(request, 'confirm_delete.html', {'user_obj': user_obj})

@token_required(required_role='admin')
@csrf_protect
@require_http_methods(["POST"])
def create_account_ajax(request):
    """AJAX endpoint for creating accounts inline."""
    try:
        data = json.loads(request.body)
        
        username = data.get('username', '').strip()
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip()
        role = data.get('role', '').strip()
        is_active = data.get('is_active', 'true') == 'true'
        
        # Validate username
        if not username:
            return JsonResponse({'success': False, 'error': 'Username is required'})
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'error': f'Username "{username}" already exists'})
        
        # Create user with a default password (they should change it later)
        with transaction.atomic():
            new_user = User.objects.create_user(
                username=username,
                password='ChangeMe123!'  # Default password
            )
            new_user.first_name = first_name
            new_user.last_name = last_name
            new_user.email = email
            new_user.is_active = is_active
            
            # Set role if your User model has this field
            if hasattr(new_user, 'role'):
                setattr(new_user, 'role', role)
            
            new_user.save()
        
        logger.info(f"Admin {request.user.username} created new user: {username}")
        
        return JsonResponse({
            'success': True,
            'message': f'Account created successfully. Default password: ChangeMe123!',
            'user_id': new_user.id
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'})
    except IntegrityError as e:
        logger.exception(f"IntegrityError creating user via AJAX: {str(e)}")
        return JsonResponse({'success': False, 'error': 'Database error occurred'})
    except Exception as e:
        logger.exception(f"Unexpected error in create_account_ajax: {str(e)}")
        return JsonResponse({'success': False, 'error': 'An unexpected error occurred'})
    
@token_required(required_role="admin")
def upload_dashboard_file(request):
    if request.method != "POST":
        return redirect("main_page")

    dashboard_key = request.POST.get("dashboard_key")
    excel_file = request.FILES.get("excel_file")

    if not dashboard_key or not excel_file:
        messages.error(request, "Please select a dashboard and choose a file.")
        return redirect("main_page")

    folder = DASHBOARD_FOLDER_MAP.get(dashboard_key)
    if not folder:
        messages.error(request, "Invalid dashboard selection.")
        return redirect("main_page")

    ext = excel_file.name.split(".")[-1]
    object_key = f"{folder}{dashboard_key}_{uuid.uuid4()}.{ext}"

    s3.upload_fileobj(
        excel_file,
        settings.AWS_STORAGE_BUCKET_NAME,
        object_key,
        ExtraArgs={"ContentType": excel_file.content_type,"ACL": "public-read",},
    )

    messages.success(request, "File uploaded successfully for this dashboard.")
    return redirect("main_page")


# ==================== Dashboard Download View ====================

@token_required(required_role='admin')
def download_dashboard_file(request):
    """Download the selected dashboard Excel file from S3"""
    
    file_key = request.GET.get('file')
    
    if not file_key:
        messages.error(request, 'No file specified for download')
        return redirect('dashboard1')
    
    try:
        # Get the file from S3
        response = s3.get_object(
            Bucket=settings.AWS_STORAGE_BUCKET_NAME,
            Key=file_key
        )
        file_content = response['Body'].read()
        
        # Extract filename from key
        filename = os.path.basename(file_key)
        
        # Prepare HTTP response for file download
        http_response = HttpResponse(
            file_content,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        http_response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        logger.info(f"Admin {request.user.username} downloaded file: {filename}")
        return http_response
        
    except ClientError as e:
        error_code = e.response.get('Error', {}).get('Code', 'Unknown')
        logger.exception(f"S3 ClientError downloading file {file_key}: {error_code}")
        messages.error(request, f'Error downloading file from S3: {error_code}')
        return redirect('dashboard1')
    except Exception as e:
        logger.exception(f"Unexpected error downloading file {file_key}: {str(e)}")
        messages.error(request, f'Unexpected error downloading file: {str(e)}')
        return redirect('dashboard1')
