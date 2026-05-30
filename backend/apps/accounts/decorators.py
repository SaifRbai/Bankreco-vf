from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            messages.error(request, "Accès réservé aux administrateurs.")
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def client_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'client':
            messages.error(request, "Accès réservé aux clients.")
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def advisor_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'advisor':
            messages.error(request, "Accès réservé aux conseillers bancaires.")
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper
