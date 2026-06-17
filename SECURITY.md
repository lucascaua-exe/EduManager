# Política de Segurança

## Versões suportadas

| Versão | Suportada          |
| ------ | ------------------ |
| main   | :white_check_mark: |

## Reportar uma vulnerabilidade

Se você encontrou uma falha de segurança no EduManager:

1. **Não** abra uma issue pública com detalhes do exploit.
2. Envie um e-mail para o mantenedor do repositório (ou abra um **Security Advisory** privado no GitHub, se disponível).
3. Inclua: descrição do problema, passos para reproduzir, impacto estimado e, se possível, sugestão de correção.

Responderemos em até **7 dias úteis** com confirmação de recebimento e próximos passos.

## Boas práticas para deploy

- Defina `SECRET_KEY` forte e única em produção (`DEBUG=False`).
- Configure `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` com o domínio real.
- Use HTTPS (Railway/proxy reverso); o projeto habilita cookies seguros e HSTS quando `DEBUG=False`.
- **Não** execute `populate_demo` em produção (senhas fracas de demonstração).
- Restrinja acesso ao Django Admin (`/admin/`) apenas a administradores com `is_staff`.

## Escopo

Este projeto é um sistema educacional de portfólio. Trate dados reais de alunos conforme a LGPD e políticas da sua instituição.
