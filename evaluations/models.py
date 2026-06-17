from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count, Q


class Avaliacao(models.Model):
    """Registro de nota lançada pelo professor."""

    class Tipo(models.TextChoices):
        PROVA = 'prova', 'Prova'
        TRABALHO = 'trabalho', 'Trabalho'
        SEMINARIO = 'seminario', 'Seminário'
        PRATICA = 'pratica', 'Prática'
        RECUPERACAO = 'recuperacao', 'Recuperação'

    matricula = models.ForeignKey(
        'academic.Matricula',
        on_delete=models.CASCADE,
        related_name='avaliacoes',
        verbose_name='Matrícula',
    )
    turma_disciplina = models.ForeignKey(
        'academic.TurmaDisciplina',
        on_delete=models.CASCADE,
        related_name='avaliacoes',
        verbose_name='Disciplina da turma',
    )
    tipo = models.CharField(max_length=20, choices=Tipo.choices, default=Tipo.PROVA)
    titulo = models.CharField(max_length=100, verbose_name='Título/Descrição')
    nota = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('10'))],
        verbose_name='Nota',
    )
    peso = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=Decimal('1.0'),
        validators=[MinValueValidator(Decimal('0.1')), MaxValueValidator(Decimal('5'))],
        verbose_name='Peso',
    )
    data_avaliacao = models.DateField(verbose_name='Data da avaliação')
    lancado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='notas_lancadas',
        verbose_name='Lançado por',
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Avaliação / Nota'
        verbose_name_plural = 'Avaliações / Notas'
        ordering = ['-data_avaliacao']

    def __str__(self):
        return f'{self.matricula.aluno.get_full_name()} — {self.titulo}: {self.nota}'

    def clean(self):
        if self.matricula.turma_id != self.turma_disciplina.turma_id:
            raise ValidationError('A matrícula deve pertencer à mesma turma da disciplina.')


class Frequencia(models.Model):
    """Controle de presença por aula."""

    matricula = models.ForeignKey(
        'academic.Matricula',
        on_delete=models.CASCADE,
        related_name='frequencias',
        verbose_name='Matrícula',
    )
    turma_disciplina = models.ForeignKey(
        'academic.TurmaDisciplina',
        on_delete=models.CASCADE,
        related_name='frequencias',
        verbose_name='Disciplina da turma',
    )
    data_aula = models.DateField(verbose_name='Data da aula')
    presente = models.BooleanField(default=True, verbose_name='Presente')
    observacao = models.CharField(max_length=200, blank=True, verbose_name='Observação')
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='frequencias_registradas',
        verbose_name='Registrado por',
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Frequência'
        verbose_name_plural = 'Frequências'
        unique_together = ('matricula', 'turma_disciplina', 'data_aula')
        ordering = ['-data_aula']

    def __str__(self):
        status = 'Presente' if self.presente else 'Falta'
        return f'{self.matricula.aluno.get_full_name()} — {self.data_aula}: {status}'


class BoletimService:
    """Serviço de cálculo de médias, frequência e situação final."""

    @staticmethod
    def calcular_media_ponderada(avaliacoes):
        if not avaliacoes:
            return None
        total_peso = sum(a.peso for a in avaliacoes)
        if total_peso == 0:
            return None
        soma = sum(a.nota * a.peso for a in avaliacoes)
        return round(soma / total_peso, 2)

    @staticmethod
    def calcular_frequencia_percentual(frequencias):
        total = frequencias.count()
        if total == 0:
            return Decimal('100.00')
        presentes = frequencias.filter(presente=True).count()
        return round(Decimal(presentes) / Decimal(total) * 100, 2)

    @classmethod
    def situacao_final(cls, media, frequencia_pct):
        nota_min = Decimal(str(settings.NOTA_APROVACAO))
        freq_min = Decimal(str(settings.FREQUENCIA_MINIMA))

        if media is None:
            return 'pendente', 'Pendente'

        if media >= nota_min and frequencia_pct >= freq_min:
            return 'aprovado', 'Aprovado'
        if media < nota_min and frequencia_pct >= freq_min:
            return 'reprovado', 'Reprovado por nota'
        if media >= nota_min and frequencia_pct < freq_min:
            return 'reprovado', 'Reprovado por frequência'
        return 'reprovado', 'Reprovado'

    @classmethod
    def gerar_boletim_aluno(cls, matricula):
        """Retorna lista de disciplinas com média, frequência e situação."""
        itens = []
        turma_disciplinas = matricula.turma.disciplinas_turma.select_related(
            'disciplina', 'professor'
        )

        for td in turma_disciplinas:
            avaliacoes = list(
                Avaliacao.objects.filter(matricula=matricula, turma_disciplina=td)
            )
            frequencias = Frequencia.objects.filter(matricula=matricula, turma_disciplina=td)
            media = cls.calcular_media_ponderada(avaliacoes)
            freq_pct = cls.calcular_frequencia_percentual(frequencias)
            codigo, situacao = cls.situacao_final(media, freq_pct)

            itens.append({
                'turma_disciplina': td,
                'disciplina': td.disciplina,
                'professor': td.professor,
                'avaliacoes': avaliacoes,
                'media': media,
                'frequencia_percentual': freq_pct,
                'situacao_codigo': codigo,
                'situacao': situacao,
            })

        return itens

    @classmethod
    def pendencias_aluno(cls, matricula):
        boletim = cls.gerar_boletim_aluno(matricula)
        pendencias = []
        for item in boletim:
            if item['situacao_codigo'] == 'pendente':
                pendencias.append({
                    'disciplina': item['disciplina'].nome,
                    'motivo': 'Notas ou frequência incompletas',
                })
            elif item['situacao_codigo'] == 'reprovado':
                pendencias.append({
                    'disciplina': item['disciplina'].nome,
                    'motivo': item['situacao'],
                })
        return pendencias
