from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def role_required(test_func):
    """Exige autenticação; retorna 403 se o perfil não tiver permissão."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not test_func(request.user):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator


def administrador_required(view_func):
    return role_required(lambda u: u.is_administrador)(view_func)


def professor_required(view_func):
    return role_required(lambda u: u.is_professor or u.is_administrador)(view_func)


def aluno_required(view_func):
    return role_required(lambda u: u.is_aluno or u.is_administrador)(view_func)
