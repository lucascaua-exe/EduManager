from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from academic.models import Matricula, TurmaDisciplina
from accounts.decorators import aluno_required, professor_required

from .forms import AvaliacaoForm, FrequenciaLoteForm
from .models import Avaliacao, BoletimService, Frequencia


@login_required
@professor_required
def painel_professor(request):
    disciplinas = (
        TurmaDisciplina.objects.filter(professor=request.user)
        .select_related('turma', 'disciplina', 'turma__curso')
        .annotate(
            num_alunos=Count(
                'turma__matriculas',
                filter=Q(turma__matriculas__status=Matricula.Status.ATIVA),
                distinct=True,
            ),
            num_avaliacoes=Count('avaliacoes', distinct=True),
        )
        .order_by('turma__codigo', 'disciplina__nome')
    )
    turma_ids = disciplinas.values_list('turma_id', flat=True).distinct()
    stats = {
        'total_disciplinas': disciplinas.count(),
        'total_turmas': len(set(turma_ids)),
        'total_alunos': Matricula.objects.filter(
            turma_id__in=turma_ids,
            status=Matricula.Status.ATIVA,
        ).count() if turma_ids else 0,
        'total_avaliacoes': Avaliacao.objects.filter(
            turma_disciplina__professor=request.user,
        ).count(),
    }
    return render(request, 'evaluations/professor_dashboard.html', {
        'disciplinas': disciplinas,
        **stats,
    })


@login_required
@professor_required
def lancar_notas(request, turma_disciplina_id):
    td = get_object_or_404(
        TurmaDisciplina.objects.select_related('turma', 'disciplina'),
        pk=turma_disciplina_id,
        professor=request.user,
    )
    matriculas = Matricula.objects.filter(
        turma=td.turma,
        status=Matricula.Status.ATIVA,
    ).select_related('aluno')

    if request.method == 'POST':
        form = AvaliacaoForm(request.POST)
        form.fields['matricula'].queryset = matriculas
        if form.is_valid():
            avaliacao = form.save(commit=False)
            avaliacao.turma_disciplina = td
            avaliacao.lancado_por = request.user
            avaliacao.full_clean()
            avaliacao.save()
            messages.success(request, 'Nota lançada com sucesso.')
            return redirect('evaluations:lancar_notas', turma_disciplina_id=td.pk)
    else:
        form = AvaliacaoForm(initial={'data_avaliacao': date.today()})
        form.fields['matricula'].queryset = matriculas

    avaliacoes = Avaliacao.objects.filter(turma_disciplina=td).select_related(
        'matricula__aluno'
    )[:50]

    return render(request, 'evaluations/lancar_notas.html', {
        'turma_disciplina': td,
        'matriculas': matriculas,
        'form': form,
        'avaliacoes': avaliacoes,
    })


@login_required
@professor_required
def lancar_frequencia(request, turma_disciplina_id):
    td = get_object_or_404(
        TurmaDisciplina.objects.select_related('turma', 'disciplina'),
        pk=turma_disciplina_id,
        professor=request.user,
    )
    matriculas = Matricula.objects.filter(
        turma=td.turma,
        status=Matricula.Status.ATIVA,
    ).select_related('aluno').order_by('aluno__first_name', 'aluno__last_name')

    data_consulta = request.GET.get('data')
    if data_consulta:
        try:
            data_inicial = date.fromisoformat(data_consulta)
        except ValueError:
            data_inicial = date.today()
    else:
        data_inicial = date.today()

    if request.method == 'POST':
        form = FrequenciaLoteForm(request.POST, matriculas=matriculas)
        if form.is_valid():
            data_aula = form.cleaned_data['data_aula']
            for matricula in matriculas:
                presente = form.cleaned_data.get(f'presente_{matricula.pk}', False)
                Frequencia.objects.update_or_create(
                    matricula=matricula,
                    turma_disciplina=td,
                    data_aula=data_aula,
                    defaults={
                        'presente': presente,
                        'registrado_por': request.user,
                    },
                )
            messages.success(request, 'Frequência registrada com sucesso.')
            return redirect('evaluations:lancar_frequencia', turma_disciplina_id=td.pk)
    else:
        form = FrequenciaLoteForm(matriculas=matriculas, initial={'data_aula': data_inicial})

    presencas_map = dict(
        Frequencia.objects.filter(
            turma_disciplina=td,
            data_aula=data_inicial,
        ).values_list('matricula_id', 'presente')
    )
    alunos_presenca = [
        {
            'matricula': matricula,
            'presente': presencas_map.get(matricula.pk, True),
            'ja_registrado': matricula.pk in presencas_map,
        }
        for matricula in matriculas
    ]

    frequencias = Frequencia.objects.filter(turma_disciplina=td).select_related(
        'matricula__aluno'
    ).order_by('-data_aula')[:50]

    return render(request, 'evaluations/lancar_frequencia.html', {
        'turma_disciplina': td,
        'matriculas': matriculas,
        'alunos_presenca': alunos_presenca,
        'form': form,
        'frequencias': frequencias,
        'total_alunos': matriculas.count(),
        'total_registros': Frequencia.objects.filter(turma_disciplina=td).count(),
        'data_inicial': data_inicial,
        'tem_registro_dia': bool(presencas_map),
    })


@login_required
@aluno_required
def boletim_aluno(request):
    matricula_id = request.GET.get('matricula')
    matriculas = Matricula.objects.filter(
        aluno=request.user,
        status=Matricula.Status.ATIVA,
    ).select_related('turma', 'turma__curso')

    matricula = None
    boletim = []
    pendencias = []
    stats = {
        'total_disciplinas': 0,
        'aprovadas': 0,
        'reprovadas': 0,
        'pendentes': 0,
        'media_geral': None,
        'frequencia_media': None,
    }

    if matriculas.exists():
        if matricula_id:
            matricula = get_object_or_404(matriculas, pk=matricula_id)
        else:
            matricula = matriculas.first()

        boletim = BoletimService.gerar_boletim_aluno(matricula)
        pendencias = BoletimService.pendencias_aluno(matricula)

        medias = [item['media'] for item in boletim if item['media'] is not None]
        freqs = [float(item['frequencia_percentual']) for item in boletim]

        stats = {
            'total_disciplinas': len(boletim),
            'aprovadas': sum(1 for i in boletim if i['situacao_codigo'] == 'aprovado'),
            'reprovadas': sum(1 for i in boletim if i['situacao_codigo'] == 'reprovado'),
            'pendentes': sum(1 for i in boletim if i['situacao_codigo'] == 'pendente'),
            'media_geral': round(sum(medias) / len(medias), 2) if medias else None,
            'frequencia_media': round(sum(freqs) / len(freqs), 1) if freqs else None,
        }

    return render(request, 'evaluations/boletim.html', {
        'matriculas': matriculas,
        'matricula_selecionada': matricula,
        'boletim': boletim,
        'pendencias': pendencias,
        'stats': stats,
    })
