from io import BytesIO

from django.conf import settings
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from evaluations.models import BoletimService

# Paleta oficial EduManager
COR_PRIMARIA = colors.HexColor('#004A80')
COR_SECUNDARIA = colors.HexColor('#00A896')
COR_ACCENT = colors.HexColor('#48CAE4')


def _estilos():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='TituloEdu',
        parent=styles['Heading1'],
        textColor=COR_PRIMARIA,
        fontSize=18,
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        name='SubtituloEdu',
        parent=styles['Heading2'],
        textColor=COR_SECUNDARIA,
        fontSize=12,
        spaceAfter=8,
    ))
    return styles


def _cabecalho_pdf(story, styles, titulo, subtitulo=''):
    story.append(Paragraph('EduManager — Sistema de Gestão Escolar', styles['TituloEdu']))
    story.append(Paragraph(titulo, styles['SubtituloEdu']))
    if subtitulo:
        story.append(Paragraph(subtitulo, styles['Normal']))
    story.append(Spacer(1, 0.5 * cm))


def gerar_pdf_boletim_aluno(matricula):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = _estilos()
    story = []

    aluno = matricula.aluno
    turma = matricula.turma
    _cabecalho_pdf(
        story,
        styles,
        'Boletim Escolar',
        f'Aluno: {aluno.get_full_name()} | Matrícula: {aluno.matricula or aluno.username} | '
        f'Turma: {turma.codigo} — {turma.nome} ({turma.ano_letivo})',
    )

    boletim = BoletimService.gerar_boletim_aluno(matricula)
    dados = [['Disciplina', 'Professor', 'Média', 'Freq. (%)', 'Situação']]

    for item in boletim:
        media = f"{item['media']:.2f}" if item['media'] is not None else '—'
        dados.append([
            item['disciplina'].nome,
            item['professor'].get_full_name(),
            media,
            f"{item['frequencia_percentual']:.1f}%",
            item['situacao'],
        ])

    tabela = Table(dados, colWidths=[6 * cm, 4.5 * cm, 2 * cm, 2.5 * cm, 3 * cm])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COR_PRIMARIA),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    story.append(tabela)
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(
        f'Critérios: média mínima {settings.NOTA_APROVACAO} | frequência mínima {settings.FREQUENCIA_MINIMA}%',
        styles['Normal'],
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer


def gerar_pdf_turma(turma):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = _estilos()
    story = []

    _cabecalho_pdf(
        story,
        styles,
        'Relatório por Turma',
        f'Turma: {turma.codigo} — {turma.nome} | Curso: {turma.curso.nome} | Ano: {turma.ano_letivo}',
    )

    matriculas = turma.matriculas.filter(status='ativa').select_related('aluno')
    dados = [['Aluno', 'Matrícula', 'Disciplinas', 'Aprovados', 'Reprovados', 'Pendentes']]

    for matricula in matriculas:
        boletim = BoletimService.gerar_boletim_aluno(matricula)
        total = len(boletim)
        aprovados = sum(1 for b in boletim if b['situacao_codigo'] == 'aprovado')
        reprovados = sum(1 for b in boletim if b['situacao_codigo'] == 'reprovado')
        pendentes = sum(1 for b in boletim if b['situacao_codigo'] == 'pendente')
        dados.append([
            matricula.aluno.get_full_name(),
            matricula.aluno.matricula or '—',
            str(total),
            str(aprovados),
            str(reprovados),
            str(pendentes),
        ])

    tabela = Table(dados, colWidths=[5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COR_PRIMARIA),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    story.append(tabela)

    doc.build(story)
    buffer.seek(0)
    return buffer


def gerar_pdf_disciplina(turma_disciplina):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = _estilos()
    story = []

    td = turma_disciplina
    _cabecalho_pdf(
        story,
        styles,
        'Relatório por Disciplina',
        f'Disciplina: {td.disciplina.nome} | Turma: {td.turma.codigo} | '
        f'Professor: {td.professor.get_full_name()}',
    )

    matriculas = td.turma.matriculas.filter(status='ativa').select_related('aluno')
    dados = [['Aluno', 'Matrícula', 'Média', 'Frequência (%)', 'Situação']]

    for matricula in matriculas:
        boletim = BoletimService.gerar_boletim_aluno(matricula)
        item = next((b for b in boletim if b['turma_disciplina'].pk == td.pk), None)
        if item:
            media = f"{item['media']:.2f}" if item['media'] is not None else '—'
            dados.append([
                matricula.aluno.get_full_name(),
                matricula.aluno.matricula or '—',
                media,
                f"{item['frequencia_percentual']:.1f}%",
                item['situacao'],
            ])

    tabela = Table(dados, colWidths=[5.5 * cm, 3 * cm, 2.5 * cm, 3 * cm, 4 * cm])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COR_SECUNDARIA),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    story.append(tabela)

    doc.build(story)
    buffer.seek(0)
    return buffer
