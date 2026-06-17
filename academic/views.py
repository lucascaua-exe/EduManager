from django.contrib.auth.decorators import login_required
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, render

from accounts.decorators import administrador_required, aluno_required

from .models import Curso, Disciplina, Matricula, Turma


@login_required
@administrador_required
def listar_cursos(request):
    base = Curso.objects.filter(ativo=True)
    totais = base.aggregate(
        total_cursos=Count('id'),
        total_turmas=Count('turmas', filter=Q(turmas__ativo=True), distinct=True),
        total_disciplinas=Count('disciplinas', filter=Q(disciplinas__ativo=True), distinct=True),
    )
    cursos = (
        base.annotate(
            num_turmas=Count('turmas', filter=Q(turmas__ativo=True), distinct=True),
            num_disciplinas=Count('disciplinas', filter=Q(disciplinas__ativo=True), distinct=True),
        )
        .prefetch_related(
            Prefetch('turmas', queryset=Turma.objects.filter(ativo=True).order_by('-ano_letivo', 'nome')),
            Prefetch('disciplinas', queryset=Disciplina.objects.filter(ativo=True).order_by('nome')),
        )
        .order_by('nome')
    )
    return render(request, 'academic/cursos_list.html', {
        'cursos': cursos,
        **totais,
    })


@login_required
@administrador_required
def detalhe_turma(request, pk):
    turma = get_object_or_404(
        Turma.objects.select_related('curso').prefetch_related(
            'disciplinas_turma__disciplina',
            'disciplinas_turma__professor',
            'matriculas__aluno',
        ),
        pk=pk,
    )
    return render(request, 'academic/turma_detail.html', {'turma': turma})


@login_required
@aluno_required
def minhas_matriculas(request):
    matriculas = Matricula.objects.filter(
        aluno=request.user,
        status=Matricula.Status.ATIVA,
    ).select_related('turma', 'turma__curso')
    return render(request, 'academic/minhas_matriculas.html', {'matriculas': matriculas})
