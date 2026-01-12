from django import template

register = template.Library()

@register.filter
def can_access(user, dashboard_num):
    """
    Template filter to check if user can access a dashboard.
    Usage: {% if user|can_access:1 %}
    """
    if not hasattr(user, 'can_access_dashboard'):
        return False
    return user.can_access_dashboard(dashboard_num)
