from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Curso(models.Model):
    nome = models.CharField(max_length=200, verbose_name='Nome do curso')
    codigo = models.CharField(max_length=20, unique=True, verbose_name='Código')
    descricao = models.TextField(blank=True, verbose_name='Descrição')
    carga_horaria = models.PositiveIntegerField(default=0, verbose_name='Carga horária (h)')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Curso'
        verbose_name_plural = 'Cursos'
        ordering = ['nome']

    def __str__(self):
        return f'{self.codigo} — {self.nome}'


class Disciplina(models.Model):
    nome = models.CharField(max_length=200, verbose_name='Nome')
    codigo = models.CharField(max_length=20, unique=True, verbose_name='Código')
    carga_horaria = models.PositiveIntegerField(default=40, verbose_name='Carga horária (h)')
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name='disciplinas',
        verbose_name='Curso',
    )
    ativo = models.BooleanField(default=True, verbose_name='Ativo')

    class Meta:
        verbose_name = 'Disciplina'
        verbose_name_plural = 'Disciplinas'
        ordering = ['nome']

    def __str__(self):
        return f'{self.codigo} — {self.nome}'


class Turma(models.Model):
    class Turno(models.TextChoices):
        MATUTINO = 'matutino', 'Matutino'
        VESPERTINO = 'vespertino', 'Vespertino'
        NOTURNO = 'noturno', 'Noturno'
        INTEGRAL = 'integral', 'Integral'

    nome = models.CharField(max_length=100, verbose_name='Nome/Turma')
    codigo = models.CharField(max_length=30, unique=True, verbose_name='Código')
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name='turmas',
        verbose_name='Curso',
    )
    ano_letivo = models.PositiveIntegerField(verbose_name='Ano letivo')
    turno = models.CharField(max_length=20, choices=Turno.choices, default=Turno.MATUTINO)
    ativo = models.BooleanField(default=True, verbose_name='Ativa')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Turma'
        verbose_name_plural = 'Turmas'
        ordering = ['-ano_letivo', 'nome']

    def __str__(self):
        return f'{self.codigo} — {self.nome} ({self.ano_letivo})'


class TurmaDisciplina(models.Model):
    """Vincula disciplina, turma e professor responsável."""

    turma = models.ForeignKey(
        Turma,
        on_delete=models.CASCADE,
        related_name='disciplinas_turma',
        verbose_name='Turma',
    )
    disciplina = models.ForeignKey(
        Disciplina,
        on_delete=models.CASCADE,
        related_name='turmas_disciplina',
        verbose_name='Disciplina',
    )
    professor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='disciplinas_lecionadas',
        limit_choices_to={'perfil': 'professor'},
        verbose_name='Professor',
    )
    carga_horaria = models.PositiveIntegerField(default=40, verbose_name='Carga horária (h)')

    class Meta:
        verbose_name = 'Disciplina da Turma'
        verbose_name_plural = 'Disciplinas das Turmas'
        unique_together = ('turma', 'disciplina')
        ordering = ['turma', 'disciplina__nome']

    def __str__(self):
        return f'{self.turma.codigo} — {self.disciplina.nome} ({self.professor.get_full_name()})'

    def clean(self):
        if self.disciplina.curso_id != self.turma.curso_id:
            raise ValidationError('A disciplina deve pertencer ao mesmo curso da turma.')


class Matricula(models.Model):
    class Status(models.TextChoices):
        ATIVA = 'ativa', 'Ativa'
        TRANCADA = 'trancada', 'Trancada'
        CONCLUIDA = 'concluida', 'Concluída'
        CANCELADA = 'cancelada', 'Cancelada'

    aluno = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='matriculas',
        limit_choices_to={'perfil': 'aluno'},
        verbose_name='Aluno',
    )
    turma = models.ForeignKey(
        Turma,
        on_delete=models.CASCADE,
        related_name='matriculas',
        verbose_name='Turma',
    )
    data_matricula = models.DateField(auto_now_add=True, verbose_name='Data da matrícula')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ATIVA,
        verbose_name='Status',
    )

    class Meta:
        verbose_name = 'Matrícula'
        verbose_name_plural = 'Matrículas'
        unique_together = ('aluno', 'turma')
        ordering = ['-data_matricula']

    def __str__(self):
        return f'{self.aluno.get_full_name()} — {self.turma.codigo}'
