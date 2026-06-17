from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.relatorios_index, name='index'),
    path('pdf/turma/<int:pk>/', views.pdf_turma, name='pdf_turma'),
    path('pdf/disciplina/<int:pk>/', views.pdf_disciplina, name='pdf_disciplina'),
    path('pdf/aluno/<int:matricula_id>/', views.pdf_aluno, name='pdf_aluno'),
    path('pdf/aluno/', views.pdf_aluno, name='pdf_aluno_atual'),
]
