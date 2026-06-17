from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from academic.models import Curso, Disciplina, Matricula, Turma, TurmaDisciplina
from evaluations.models import Avaliacao, Frequencia

User = get_user_model()


class Command(BaseCommand):
    help = 'Popula o banco com dados de demonstração do EduManager'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Permite execução com DEBUG=False (não use em produção real)',
        )

    def handle(self, *args, **options):
        from django.conf import settings

        if not settings.DEBUG and not options['force']:
            self.stderr.write(
                self.style.ERROR(
                    'populate_demo bloqueado em produção. Use --force apenas em ambientes de demo.'
                )
            )
            return

        self.stdout.write('Criando dados de demonstração...')

        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'first_name': 'Administrador',
                'last_name': 'Sistema',
                'email': 'admin@edumanager.local',
                'perfil': User.Perfil.ADMINISTRADOR,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        admin.set_password('admin123')
        admin.save()

        prof1, _ = User.objects.get_or_create(
            username='prof.silva',
            defaults={
                'first_name': 'Carlos',
                'last_name': 'Silva',
                'email': 'silva@edumanager.local',
                'perfil': User.Perfil.PROFESSOR,
            },
        )
        prof1.set_password('prof123')
        prof1.save()

        prof2, _ = User.objects.get_or_create(
            username='prof.santos',
            defaults={
                'first_name': 'Ana',
                'last_name': 'Santos',
                'email': 'santos@edumanager.local',
                'perfil': User.Perfil.PROFESSOR,
            },
        )
        prof2.set_password('prof123')
        prof2.save()

        alunos_data = [
            ('aluno.joao', 'João', 'Oliveira', '2024001'),
            ('aluno.maria', 'Maria', 'Costa', '2024002'),
            ('aluno.pedro', 'Pedro', 'Lima', '2024003'),
            ('aluno.julia', 'Júlia', 'Ferreira', '2024004'),
        ]
        alunos = []
        for username, first, last, matricula in alunos_data:
            aluno, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'matricula': matricula,
                    'email': f'{username}@edumanager.local',
                    'perfil': User.Perfil.ALUNO,
                },
            )
            aluno.set_password('aluno123')
            aluno.save()
            alunos.append(aluno)

        curso, _ = Curso.objects.get_or_create(
            codigo='TEC-INFO',
            defaults={
                'nome': 'Técnico em Informática',
                'descricao': 'Curso técnico integrado — inspirado na experiência SENAI.',
                'carga_horaria': 1200,
            },
        )

        disciplinas_data = [
            ('LOG001', 'Lógica de Programação', 80),
            ('BD001', 'Banco de Dados', 60),
            ('WEB001', 'Desenvolvimento Web', 80),
            ('SO001', 'Sistemas Operacionais', 40),
        ]
        disciplinas = []
        for codigo, nome, ch in disciplinas_data:
            disc, _ = Disciplina.objects.get_or_create(
                codigo=codigo,
                defaults={'nome': nome, 'carga_horaria': ch, 'curso': curso},
            )
            disciplinas.append(disc)

        turma, _ = Turma.objects.get_or_create(
            codigo='INFO-2024-A',
            defaults={
                'nome': 'Turma A',
                'curso': curso,
                'ano_letivo': 2024,
                'turno': Turma.Turno.MATUTINO,
            },
        )

        vinculos = [
            (disciplinas[0], prof1),
            (disciplinas[1], prof1),
            (disciplinas[2], prof2),
            (disciplinas[3], prof2),
        ]
        turma_disciplinas = []
        for disc, prof in vinculos:
            td, _ = TurmaDisciplina.objects.get_or_create(
                turma=turma,
                disciplina=disc,
                defaults={'professor': prof, 'carga_horaria': disc.carga_horaria},
            )
            turma_disciplinas.append(td)

        matriculas = []
        for aluno in alunos:
            mat, _ = Matricula.objects.get_or_create(
                aluno=aluno,
                turma=turma,
                defaults={'status': Matricula.Status.ATIVA},
            )
            matriculas.append(mat)

        hoje = date.today()
        for i, matricula in enumerate(matriculas):
            for td in turma_disciplinas:
                for dia in range(5):
                    data_aula = hoje - timedelta(days=dia * 7)
                    presente = not (i == 3 and dia == 0 and td.disciplina.codigo == 'LOG001')
                    Frequencia.objects.get_or_create(
                        matricula=matricula,
                        turma_disciplina=td,
                        data_aula=data_aula,
                        defaults={
                            'presente': presente,
                            'registrado_por': td.professor,
                        },
                    )

                notas_base = [Decimal('8.5'), Decimal('7.0'), Decimal('9.0')]
                nota_valor = notas_base[i % 3] - (Decimal('2') if i == 3 and td.disciplina.codigo == 'BD001' else Decimal('0'))
                Avaliacao.objects.get_or_create(
                    matricula=matricula,
                    turma_disciplina=td,
                    titulo='Prova 1',
                    defaults={
                        'tipo': Avaliacao.Tipo.PROVA,
                        'nota': max(nota_valor, Decimal('3')),
                        'peso': Decimal('2'),
                        'data_avaliacao': hoje - timedelta(days=30),
                        'lancado_por': td.professor,
                    },
                )
                Avaliacao.objects.get_or_create(
                    matricula=matricula,
                    turma_disciplina=td,
                    titulo='Trabalho Prático',
                    defaults={
                        'tipo': Avaliacao.Tipo.TRABALHO,
                        'nota': max(nota_valor + Decimal('0.5'), Decimal('5')),
                        'peso': Decimal('1'),
                        'data_avaliacao': hoje - timedelta(days=15),
                        'lancado_por': td.professor,
                    },
                )

        self.stdout.write(self.style.SUCCESS('Dados de demonstração criados com sucesso!'))
        self.stdout.write('')
        self.stdout.write('Credenciais de acesso:')
        self.stdout.write('  Admin:     admin / admin123')
        self.stdout.write('  Professor: prof.silva / prof123  |  prof.santos / prof123')
        self.stdout.write('  Aluno:     aluno.joao / aluno123  (e demais alunos)')
