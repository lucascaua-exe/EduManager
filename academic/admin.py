from django.contrib import admin

from .models import Curso, Disciplina, Matricula, Turma, TurmaDisciplina


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'carga_horaria', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('codigo', 'nome')


@admin.register(Disciplina)
class DisciplinaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'curso', 'carga_horaria', 'ativo')
    list_filter = ('curso', 'ativo')
    search_fields = ('codigo', 'nome')


class TurmaDisciplinaInline(admin.TabularInline):
    model = TurmaDisciplina
    extra = 1
    autocomplete_fields = ('professor', 'disciplina')


class MatriculaInline(admin.TabularInline):
    model = Matricula
    extra = 0
    autocomplete_fields = ('aluno',)


@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'curso', 'ano_letivo', 'turno', 'ativo')
    list_filter = ('curso', 'ano_letivo', 'turno', 'ativo')
    search_fields = ('codigo', 'nome')
    inlines = [TurmaDisciplinaInline, MatriculaInline]


@admin.register(TurmaDisciplina)
class TurmaDisciplinaAdmin(admin.ModelAdmin):
    list_display = ('turma', 'disciplina', 'professor', 'carga_horaria')
    list_filter = ('turma__curso', 'turma__ano_letivo')
    search_fields = ('turma__codigo', 'disciplina__nome', 'professor__first_name')
    autocomplete_fields = ('turma', 'disciplina', 'professor')


@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ('aluno', 'turma', 'status', 'data_matricula')
    list_filter = ('status', 'turma__curso', 'turma__ano_letivo')
    search_fields = ('aluno__first_name', 'aluno__last_name', 'aluno__matricula', 'turma__codigo')
    autocomplete_fields = ('aluno', 'turma')
