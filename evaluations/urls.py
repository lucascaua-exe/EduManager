from django.urls import path

from . import views

app_name = 'evaluations'

urlpatterns = [
    path('professor/', views.painel_professor, name='professor_dashboard'),
    path(
        'professor/disciplina/<int:turma_disciplina_id>/notas/',
        views.lancar_notas,
        name='lancar_notas',
    ),
    path(
        'professor/disciplina/<int:turma_disciplina_id>/frequencia/',
        views.lancar_frequencia,
        name='lancar_frequencia',
    ),
    path('aluno/boletim/', views.boletim_aluno, name='boletim'),
]
