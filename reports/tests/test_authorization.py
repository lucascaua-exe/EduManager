from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from academic.models import Curso, Matricula, Turma

User = get_user_model()


class AuthorizationTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.curso = Curso.objects.create(
            nome='Técnico em Informática',
            codigo='TI-001',
        )
        self.turma = Turma.objects.create(
            nome='Turma A',
            codigo='TI-2025-A',
            curso=self.curso,
            ano_letivo=2025,
        )
        self.admin = User.objects.create_user(
            username='admin_test',
            password='AdminPass123!',
            perfil=User.Perfil.ADMINISTRADOR,
        )
        self.professor = User.objects.create_user(
            username='prof_test',
            password='ProfPass123!',
            perfil=User.Perfil.PROFESSOR,
        )
        self.aluno_a = User.objects.create_user(
            username='aluno_a',
            password='AlunoPass123!',
            perfil=User.Perfil.ALUNO,
        )
        self.aluno_b = User.objects.create_user(
            username='aluno_b',
            password='AlunoPass123!',
            perfil=User.Perfil.ALUNO,
        )
        self.matricula_a = Matricula.objects.create(
            aluno=self.aluno_a,
            turma=self.turma,
            status=Matricula.Status.ATIVA,
        )
        self.matricula_b = Matricula.objects.create(
            aluno=self.aluno_b,
            turma=self.turma,
            status=Matricula.Status.ATIVA,
        )

    def test_health_endpoint_is_public(self):
        response = self.client.get(reverse('health'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')

    def test_dashboard_denies_professor_without_admin(self):
        self.client.login(username='prof_test', password='ProfPass123!')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/avaliacoes/professor/', response.url)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/conta/login/', response.url)

    def test_dashboard_allows_admin(self):
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_pdf_aluno_aluno_cannot_access_other_student(self):
        self.client.login(username='aluno_a', password='AlunoPass123!')
        url = reverse('reports:pdf_aluno', kwargs={'matricula_id': self.matricula_b.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_pdf_aluno_aluno_can_access_own(self):
        self.client.login(username='aluno_a', password='AlunoPass123!')
        url = reverse('reports:pdf_aluno', kwargs={'matricula_id': self.matricula_a.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')

    def test_pdf_aluno_professor_is_forbidden(self):
        self.client.login(username='prof_test', password='ProfPass123!')
        url = reverse('reports:pdf_aluno', kwargs={'matricula_id': self.matricula_a.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_pdf_aluno_admin_can_access_any(self):
        self.client.login(username='admin_test', password='AdminPass123!')
        url = reverse('reports:pdf_aluno', kwargs={'matricula_id': self.matricula_b.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_relatorios_index_requires_admin(self):
        self.client.login(username='prof_test', password='ProfPass123!')
        response = self.client.get(reverse('reports:index'))
        self.assertEqual(response.status_code, 403)

    def test_decorator_returns_403_not_login_redirect(self):
        self.client.login(username='prof_test', password='ProfPass123!')
        response = self.client.get(reverse('academic:cursos'))
        self.assertEqual(response.status_code, 403)
