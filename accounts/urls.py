from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import path, reverse_lazy

from .forms import LoginForm

app_name = 'accounts'


@login_required
def perfil_redirect(request):
    return redirect(request.user.get_dashboard_url())


class EduManagerLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.request.user.get_dashboard_url()


class EduManagerLogoutView(LogoutView):
    next_page = reverse_lazy('accounts:login')


urlpatterns = [
    path('login/', EduManagerLoginView.as_view(), name='login'),
    path('logout/', EduManagerLogoutView.as_view(), name='logout'),
    path('perfil/', perfil_redirect, name='perfil'),
]
