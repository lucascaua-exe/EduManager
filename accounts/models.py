from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Usuário do sistema com perfil de acesso (Administrador, Professor ou Aluno)."""

    class Perfil(models.TextChoices):
        ADMINISTRADOR = 'administrador', 'Administrador'
        PROFESSOR = 'professor', 'Professor'
        ALUNO = 'aluno', 'Aluno'

    perfil = models.CharField(
        max_length=20,
        choices=Perfil.choices,
        default=Perfil.ALUNO,
        verbose_name='Perfil de acesso',
    )
    cpf = models.CharField(max_length=14, blank=True, verbose_name='CPF')
    telefone = models.CharField(max_length=20, blank=True, verbose_name='Telefone')
    data_nascimento = models.DateField(null=True, blank=True, verbose_name='Data de nascimento')
    matricula = models.CharField(max_length=20, blank=True, unique=True, null=True, verbose_name='Matrícula')

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
        ordering = ['first_name', 'last_name']

    def __str__(self):
        nome = self.get_full_name() or self.username
        return f'{nome} ({self.get_perfil_display()})'

    @property
    def is_administrador(self):
        return self.perfil == self.Perfil.ADMINISTRADOR or self.is_superuser

    @property
    def is_professor(self):
        return self.perfil == self.Perfil.PROFESSOR

    @property
    def is_aluno(self):
        return self.perfil == self.Perfil.ALUNO

    def get_dashboard_url(self):
        if self.is_administrador:
            return '/'
        if self.is_professor:
            return '/avaliacoes/professor/'
        return '/avaliacoes/aluno/boletim/'

    def save(self, *args, **kwargs):
        if self.is_superuser or self.perfil == self.Perfil.ADMINISTRADOR:
            self.is_staff = True
        elif self.perfil in (self.Perfil.PROFESSOR, self.Perfil.ALUNO):
            self.is_staff = False
        super().save(*args, **kwargs)
