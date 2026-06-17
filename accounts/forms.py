from django import forms
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Usuário',
        widget=forms.TextInput(attrs={
            'class': 'form-control login-field',
            'placeholder': 'Digite seu usuário',
            'autocomplete': 'username',
            'autofocus': True,
        }),
    )
    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control login-field',
            'placeholder': 'Digite sua senha',
            'autocomplete': 'current-password',
        }),
    )

    error_messages = {
        'invalid_login': 'Usuário ou senha inválidos. Verifique e tente novamente.',
        'inactive': 'Esta conta está inativa.',
    }
