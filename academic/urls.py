from django.urls import path

from . import views

app_name = 'academic'

urlpatterns = [
    path('cursos/', views.listar_cursos, name='cursos'),
    path('turmas/<int:pk>/', views.detalhe_turma, name='turma_detail'),
    path('minhas-matriculas/', views.minhas_matriculas, name='minhas_matriculas'),
]
