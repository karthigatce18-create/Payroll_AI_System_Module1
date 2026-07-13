"""
app/utils/decorators.py
-------------------------
Custom decorators for Role-Based Access Control (RBAC).

Usage:
    @admin_required
    def some_admin_only_view():
        ...

    @employee_required
    def some_employee_only_view():
        ...

These stack on top of Flask-Login's @login_required, which should always
be applied first (or is implied here) to guarantee `current_user` exists.
"""

from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required


def admin_required(view_func):
    """Allow access only to authenticated users with role == 'admin'."""

    @wraps(view_func)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not current_user.is_admin():
            flash("You do not have permission to access that page.", "danger")
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped_view


def employee_required(view_func):
    """Allow access only to authenticated users with role == 'employee'."""

    @wraps(view_func)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not current_user.is_employee():
            flash("This page is only available to employee accounts.", "danger")
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped_view


def roles_required(*roles):
    """Generic version: @roles_required('admin', 'employee')"""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped_view(*args, **kwargs):
            if current_user.role not in roles:
                flash("You do not have permission to access that page.", "danger")
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator
