from django.contrib import admin

from .models import Avaliacao, Frequencia


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'turma_disciplina', 'titulo', 'nota', 'peso', 'data_avaliacao')
    list_filter = ('tipo', 'turma_disciplina__turma', 'data_avaliacao')
    search_fields = (
        'matricula__aluno__first_name',
        'matricula__aluno__last_name',
        'titulo',
    )
    date_hierarchy = 'data_avaliacao'
    autocomplete_fields = ('matricula', 'turma_disciplina', 'lancado_por')


@admin.register(Frequencia)
class FrequenciaAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'turma_disciplina', 'data_aula', 'presente')
    list_filter = ('presente', 'turma_disciplina__turma', 'data_aula')
    search_fields = ('matricula__aluno__first_name', 'matricula__aluno__last_name')
    date_hierarchy = 'data_aula'
    autocomplete_fields = ('matricula', 'turma_disciplina', 'registrado_por')
