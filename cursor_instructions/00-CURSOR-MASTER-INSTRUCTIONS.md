# Cursor Master Instructions — Helper

## Objetivo deste documento

Orientar o Cursor a trabalhar no **Helper** preservando as decisões funcionais já definidas nestes `.md`.

O foco é **produto, comportamento, papéis, fluxos e integração**. A stack (FastAPI, React/Vite, Auther, Postgres) segue o padrão do workspace e **não deve ser reinventada**.

---

## 1. Regra principal de trabalho

Antes de alterar qualquer parte do projeto:

1. Ler este pacote `cursor_instructions_atendimento`.
2. Ler o playbook correspondente em `promptmds` (sistema de negócio / autenticação) quando for gerar código.
3. Identificar padrões já usados no Auther e no Sistema Ponto.
4. Alterar somente o necessário.
5. Não transformar decisões abertas (`08-OPEN-DECISIONS-AND-GUARDRAILS.md`) em regra definitiva sem nova orientação.
6. Registrar neste pacote novas decisões funcionais relevantes.

---

## 2. O que o Helper é

- Plataforma **interna** de atendimento por chat.
- **Não** é um produto comercializado (não há “criar conta da minha empresa”, trial, plano nem cobrança).
- Parece mais com o **Auther** (ferramenta interna) do que com o **Sistema Ponto** (SaaS multiempresa vendável).
- Login no mesmo espírito do Ponto: a senha é conferida no **Auther**.

---

## 3. Superfícies

### Site do Helper (subdomínio próprio)

Onde admin e atendentes trabalham:

- login;
- cadastro de atendentes (admin);
- lista de atendimentos abertos;
- conversa com quem chamou pelo widget.

### Widget (balão) no Sistema Ponto

Canal de entrada do solicitante:

- balão flutuante padrão de atendimento;
- abre o chat sem ser um módulo interno do código de ponto;
- conversa nasce no Helper.

O Ponto **não** guarda mensagens nem filas. Só embute o balão e passa contexto (pessoa / empresa).

---

## 4. Separação obrigatória de sistemas

| Sistema | Papel |
|---|---|
| **Auther** | Identidade (pessoas, CPF/senha) |
| **Sistema Ponto** | Produto de ponto; hospeda o balão |
| **Helper** | Inbox de atendimento; API e site próprios |

Não misturar tabelas de chat no banco do Ponto. Não copiar senha/pessoa para o Helper.

---

## 5. Nome e pastas

- Produto: **Helper**
- Pasta do projeto: `Helper/`
- Instruções: `Helper/cursor_instructions_atendimento/`

Quando o código nascer, a estrutura esperada no repositório Helper é a padrão: `backend/`, `frontend/`, `mobile/` (mobile pode nascer vazia se não houver app nesta fase).
