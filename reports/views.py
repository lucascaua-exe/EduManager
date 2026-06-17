from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from academic.models import Curso, Disciplina, Matricula, Turma, TurmaDisciplina
from accounts.decorators import administrador_required
from accounts.models import User
from evaluations.models import Avaliacao, BoletimService, Frequencia

from .pdf import gerar_pdf_boletim_aluno, gerar_pdf_disciplina, gerar_pdf_turma


def _chart_situacao_academica():
    situacao = {'Aprovado': 0, 'Reprovado': 0, 'Pendente': 0}
    matriculas = Matricula.objects.filter(status=Matricula.Status.ATIVA).select_related('turma')

    for matricula in matriculas:
        for item in BoletimService.gerar_boletim_aluno(matricula):
            codigo = item['situacao_codigo']
            if codigo == 'aprovado':
                situacao['Aprovado'] += 1
            elif codigo == 'reprovado':
                situacao['Reprovado'] += 1
            else:
                situacao['Pendente'] += 1

    return situacao


def _build_chart_data():
    matriculas_curso = list(
        Matricula.objects.filter(status=Matricula.Status.ATIVA)
        .values('turma__curso__nome')
        .annotate(total=Count('id'))
        .order_by('-total')[:8]
    )

    matriculas_status = list(
        Matricula.objects.values('status')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    status_labels = {
        Matricula.Status.ATIVA: 'Ativa',
        Matricula.Status.TRANCADA: 'Trancada',
        Matricula.Status.CONCLUIDA: 'Concluída',
        Matricula.Status.CANCELADA: 'Cancelada',
    }

    turmas_turno = list(
        Turma.objects.filter(ativo=True)
        .values('turno')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    turno_labels = dict(Turma.Turno.choices)

    seis_meses = timezone.now().date() - timedelta(days=180)
    notas_mes = list(
        Avaliacao.objects.filter(data_avaliacao__gte=seis_meses)
        .annotate(mes=TruncMonth('data_avaliacao'))
        .values('mes')
        .annotate(media=Avg('nota'), total=Count('id'))
        .order_by('mes')
    )

    avaliacoes_tipo = list(
        Avaliacao.objects.values('tipo')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    tipo_labels = dict(Avaliacao.Tipo.choices)

    total_freq = Frequencia.objects.count()
    presentes = Frequencia.objects.filter(presente=True).count()
    media_geral = Avaliacao.objects.aggregate(valor=Avg('nota'))['valor']

    situacao = _chart_situacao_academica()

    return {
        'matriculas_curso': {
            'labels': [item['turma__curso__nome'] or 'Sem curso' for item in matriculas_curso],
            'values': [item['total'] for item in matriculas_curso],
        },
        'matriculas_status': {
            'labels': [status_labels.get(item['status'], item['status']) for item in matriculas_status],
            'values': [item['total'] for item in matriculas_status],
        },
        'turmas_turno': {
            'labels': [turno_labels.get(item['turno'], item['turno']) for item in turmas_turno],
            'values': [item['total'] for item in turmas_turno],
        },
        'notas_mes': {
            'labels': [
                item['mes'].strftime('%b/%y') if item['mes'] else '—'
                for item in notas_mes
            ],
            'medias': [float(item['media'] or 0) for item in notas_mes],
            'totais': [item['total'] for item in notas_mes],
        },
        'avaliacoes_tipo': {
            'labels': [tipo_labels.get(item['tipo'], item['tipo']) for item in avaliacoes_tipo],
            'values': [item['total'] for item in avaliacoes_tipo],
        },
        'situacao_academica': {
            'labels': list(situacao.keys()),
            'values': list(situacao.values()),
        },
        'indicadores': {
            'media_geral': float(media_geral or 0),
            'taxa_presenca': round(presentes / total_freq * 100, 1) if total_freq else 0,
        },
    }


@login_required
def dashboard(request):
    if request.user.is_aluno:
        return redirect('evaluations:boletim')
    if request.user.is_professor and not request.user.is_administrador:
        return redirect('evaluations:professor_dashboard')
    if not request.user.is_administrador:
        raise PermissionDenied

    total_freq = Frequencia.objects.count()
    presentes = Frequencia.objects.filter(presente=True).count()
    media_geral = Avaliacao.objects.aggregate(valor=Avg('nota'))['valor']

    stats = {
        'total_alunos': User.objects.filter(perfil=User.Perfil.ALUNO, is_active=True).count(),
        'total_professores': User.objects.filter(perfil=User.Perfil.PROFESSOR, is_active=True).count(),
        'total_turmas': Turma.objects.filter(ativo=True).count(),
        'total_cursos': Curso.objects.filter(ativo=True).count(),
        'total_disciplinas': Disciplina.objects.filter(ativo=True).count(),
        'total_matriculas': Matricula.objects.filter(status=Matricula.Status.ATIVA).count(),
        'total_avaliacoes': Avaliacao.objects.count(),
        'total_frequencias': total_freq,
        'media_geral': media_geral,
        'taxa_presenca': round(presentes / total_freq * 100, 1) if total_freq else 0,
    }

    turmas_recentes = Turma.objects.filter(ativo=True).select_related('curso')[:6]
    matriculas_por_curso = (
        Matricula.objects.filter(status=Matricula.Status.ATIVA)
        .values('turma__curso__nome')
        .annotate(total=Count('id'))
        .order_by('-total')[:6]
    )

    return render(request, 'reports/dashboard.html', {
        'stats': stats,
        'turmas_recentes': turmas_recentes,
        'matriculas_por_curso': matriculas_por_curso,
        'chart_data': _build_chart_data(),
    })


@login_required
@administrador_required
def relatorios_index(request):
    turmas = Turma.objects.filter(ativo=True).select_related('curso').order_by('-ano_letivo', 'nome')
    disciplinas = (
        TurmaDisciplina.objects.select_related('turma', 'disciplina', 'professor')
        .filter(turma__ativo=True)
        .order_by('turma__codigo', 'disciplina__nome')
    )
    matriculas_ativas = (
        Matricula.objects.filter(
            status=Matricula.Status.ATIVA,
            aluno__perfil=User.Perfil.ALUNO,
            aluno__is_active=True,
        )
        .select_related('aluno', 'turma', 'turma__curso')
        .order_by('aluno__first_name', 'aluno__last_name', 'turma__codigo')
    )

    return render(request, 'reports/index.html', {
        'turmas': turmas,
        'disciplinas': disciplinas,
        'matriculas_ativas': matriculas_ativas,
        'total_turmas': turmas.count(),
        'total_disciplinas': disciplinas.count(),
        'total_boletins': matriculas_ativas.count(),
    })


@login_required
@administrador_required
def pdf_turma(request, pk):
    turma = get_object_or_404(Turma.objects.select_related('curso'), pk=pk)
    buffer = gerar_pdf_turma(turma)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="relatorio_turma_{turma.codigo}.pdf"'
    return response


@login_required
@administrador_required
def pdf_disciplina(request, pk):
    td = get_object_or_404(
        TurmaDisciplina.objects.select_related('turma', 'disciplina', 'professor'),
        pk=pk,
    )
    buffer = gerar_pdf_disciplina(td)
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f'relatorio_{td.disciplina.codigo}_{td.turma.codigo}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def pdf_aluno(request, matricula_id=None):
    if request.user.is_aluno:
        pk = matricula_id or request.GET.get('matricula')
        if not pk:
            raise PermissionDenied
        matricula = get_object_or_404(
            Matricula.objects.select_related('aluno', 'turma'),
            pk=pk,
            aluno=request.user,
            status=Matricula.Status.ATIVA,
        )
    elif request.user.is_administrador:
        if not matricula_id:
            raise PermissionDenied
        matricula = get_object_or_404(
            Matricula.objects.select_related('aluno', 'turma'),
            pk=matricula_id,
        )
    else:
        raise PermissionDenied

    buffer = gerar_pdf_boletim_aluno(matricula)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="boletim_{matricula.aluno.username}.pdf"'
    )
    return response
