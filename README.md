# EduManager

**Sistema web de gestão escolar** desenvolvido em Python/Django, com controle de turmas, notas, frequência, boletim do aluno e relatórios em PDF.

Projeto de portfólio inspirado na experiência prática como Instrutor no SENAI, com foco em usabilidade, separação de perfis e boas práticas de segurança.

[![CI](https://github.com/lucascaua-exe/EduManager/actions/workflows/ci.yml/badge.svg)](https://github.com/lucascaua-exe/EduManager/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Django 4.2](https://img.shields.io/badge/django-4.2-green.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Sumário

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Perfis de acesso](#perfis-de-acesso)
- [Stack tecnológica](#stack-tecnológica)
- [Pré-requisitos](#pré-requisitos)
- [Instalação e execução](#instalação-e-execução)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Credenciais de demonstração](#credenciais-de-demonstração)
- [Docker](#docker)
- [Deploy (Railway)](#deploy-railway)
- [Testes](#testes)
- [Segurança](#segurança)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Regras pedagógicas](#regras-pedagógicas)
- [Licença](#licença)

---

## Visão geral

O **EduManager** centraliza a rotina acadêmica de uma instituição de ensino em uma única plataforma web:

- **Administradores** acompanham indicadores, gerenciam a estrutura acadêmica e exportam relatórios.
- **Professores** lançam notas e registram frequência das turmas sob sua responsabilidade.
- **Alunos** consultam boletim, situação por disciplina e matrículas ativas.

A interface utiliza Bootstrap 5 com sidebar retrátil, dashboard com gráficos (Chart.js) e telas otimizadas para cada perfil.

---

## Funcionalidades

| Módulo | Descrição |
|--------|-----------|
| **Autenticação** | Login por perfil com redirecionamento automático ao painel correto |
| **Gestão acadêmica** | Cursos, turmas, disciplinas, matrículas e vínculo professor–disciplina |
| **Avaliações** | Lançamento de notas com média ponderada e validação de regras |
| **Frequência** | Registro em lote por data, contadores e histórico |
| **Boletim** | Situação acadêmica (aprovado / reprovado / pendente) com resumo visual |
| **Relatórios PDF** | Exportação por turma, disciplina ou aluno (ReportLab) |
| **Dashboard admin** | KPIs, gráficos e visão consolidada da instituição |
| **Django Admin** | Painel administrativo com identidade visual EduManager |

---

## Perfis de acesso

| Perfil | Rotas principais | Permissões |
|--------|------------------|------------|
| **Administrador** | `/`, `/academico/`, `/relatorios/`, `/admin/` | Acesso total à gestão e relatórios |
| **Professor** | `/avaliacoes/professor/` | Notas e frequência apenas das próprias disciplinas |
| **Aluno** | `/avaliacoes/aluno/boletim/`, `/academico/minhas-matriculas/` | Boletim e matrículas próprias |

Usuários autenticados sem permissão recebem **HTTP 403** (não são redirecionados silenciosamente ao login).

---

## Stack tecnológica

| Camada | Tecnologia |
|--------|------------|
| Back-end | Python 3.11 · Django 4.2 |
| Banco de dados | SQLite (dev) · PostgreSQL (prod) |
| Front-end | HTML5 · Bootstrap 5 · Chart.js |
| Formulários | django-crispy-forms · Bootstrap 5 |
| Relatórios | ReportLab |
| Servidor | Gunicorn · WhiteNoise |
| Container | Docker · Docker Compose |
| CI/CD | GitHub Actions |
| Deploy | Railway |

---

## Pré-requisitos

- Python **3.10+** (recomendado 3.11)
- `pip` e ambiente virtual (`venv`)
- **Opcional:** Docker e Docker Compose para PostgreSQL
- **Opcional:** Conta no [Railway](https://railway.app/) para deploy

---

## Instalação e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/lucascaua-exe/EduManager.git
cd EduManager
```

### 2. Ambiente virtual e dependências

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configurar ambiente (opcional em dev)

```bash
cp .env.example .env
# Edite .env conforme necessário
```

### 4. Banco de dados e dados demo

```bash
python manage.py migrate
python manage.py populate_demo
```

### 5. Iniciar servidor

```bash
python manage.py runserver
```

Acesse: **http://127.0.0.1:8000**

---

## Variáveis de ambiente

Copie `.env.example` para `.env` e ajuste conforme o ambiente:

| Variável | Descrição | Padrão (dev) |
|----------|-----------|--------------|
| `DEBUG` | Modo debug | `True` |
| `SECRET_KEY` | Chave secreta Django | Gerada automaticamente em dev |
| `ALLOWED_HOSTS` | Hosts permitidos | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Origens CSRF (HTTPS) | — |
| `DB_ENGINE` | Engine do banco | SQLite |
| `DB_NAME`, `DB_USER`, … | Credenciais PostgreSQL | — |
| `NOTA_APROVACAO` | Média mínima | `7.0` |
| `FREQUENCIA_MINIMA` | Frequência mínima (%) | `75.0` |
| `POPULATE_DEMO` | Popular dados demo no Docker | `true` |

> Em produção: `DEBUG=False`, `SECRET_KEY` longa e aleatória, `POPULATE_DEMO=false`.

---

## Credenciais de demonstração

Disponíveis após `python manage.py populate_demo`:

| Perfil | Usuário | Senha |
|--------|---------|-------|
| Administrador | `admin` | `admin123` |
| Professor | `prof.silva` / `prof.santos` | `prof123` |
| Aluno | `aluno.joao` (+ maria, pedro, julia) | `aluno123` |

> **Atenção:** senhas fracas apenas para ambiente local/demo. Nunca use em produção.

---

## Docker

Execução com PostgreSQL via Docker Compose:

```bash
cp .env.example .env
docker compose up --build
```

Acesse: **http://localhost:8000**

O serviço `web` executa migrações e, se `POPULATE_DEMO=true`, popula dados de demonstração antes de subir o Gunicorn.

---

## Deploy (Railway)

1. Conecte este repositório ao [Railway](https://railway.app/).
2. Adicione um serviço **PostgreSQL**.
3. Configure as variáveis de ambiente:

```env
SECRET_KEY=sua-chave-secreta-longa-e-aleatoria
DEBUG=False
ALLOWED_HOSTS=seu-dominio.railway.app
CSRF_TRUSTED_ORIGINS=https://seu-dominio.railway.app
DB_ENGINE=django.db.backends.postgresql
DB_NAME=railway
DB_USER=postgres
DB_PASSWORD=...
DB_HOST=...
DB_PORT=5432
POPULATE_DEMO=false
```

4. O arquivo `railway.toml` define:
   - `migrate` + `collectstatic` no startup
   - Health check em `/health/`
   - Gunicorn como servidor WSGI

---

## Testes

```bash
python manage.py test
```

Inclui testes de autorização (IDOR em PDF, dashboard, decorators 403) em `reports/tests/`.

A pipeline CI (`.github/workflows/ci.yml`) roda automaticamente em push/PR:

- `python manage.py check`
- `python manage.py check --deploy`
- `python manage.py test`

---

## Segurança

Principais medidas implementadas:

- **Autorização por perfil** com HTTP 403 para acesso indevido
- **Boletim PDF:** aluno só acessa a própria matrícula; admin acessa todas
- **Produção:** cookies seguros, HSTS, redirecionamento HTTPS (`DEBUG=False`)
- **`populate_demo` bloqueado** em produção (flag `--force` apenas para demos)
- **Endpoint público** `/health/` para monitoramento (sem dados sensíveis)

Para reportar vulnerabilidades, consulte [SECURITY.md](SECURITY.md).

---

## Estrutura do projeto

```
EduManager/
├── config/                 # Settings, URLs, WSGI, health check
├── accounts/               # Usuários, login, decorators de perfil
├── academic/               # Cursos, turmas, disciplinas, matrículas
├── evaluations/            # Notas, frequência, boletim
├── reports/                # Dashboard admin e geração de PDFs
├── templates/              # Templates Bootstrap 5
├── static/                 # CSS, JS, imagens e logo
├── .github/workflows/      # CI GitHub Actions
├── manage.py
├── Dockerfile
├── docker-compose.yml
├── railway.toml
├── SECURITY.md
└── LICENSE
```

---

## Regras pedagógicas

Configuráveis via variáveis de ambiente:

| Regra | Variável | Padrão |
|-------|----------|--------|
| Média mínima para aprovação | `NOTA_APROVACAO` | `7.0` |
| Frequência mínima | `FREQUENCIA_MINIMA` | `75%` |

---

## Licença

Este projeto está licenciado sob a [MIT License](LICENSE).

---

<p align="center">
  Desenvolvido por <a href="https://github.com/lucascaua-exe">lucascaua-exe</a>
</p>
