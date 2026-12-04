# Log — setup inicial do Helper

**Data:** 2026-12-04  
**Sessão:** setup inicial (backend + frontend + docs)

---

## ✅ O que foi feito

- API FastAPI em `backend/` (porta 8004): auth por cookie (JWT EdDSA + janela HS256, sessions, refresh tokens, CSRF, rate limit) adaptada do Sistema Ponto, sem tenant/billing/R2/face/DPoP.
- Recursos `agents` e `conversations` (+ `POST /conversations/{id}/messages`), catálogo `/meta/resources`, envelope `{data, error}`, mensagens de erro em português.
- Seed do primeiro admin (`SEED_ADMIN_*`): upsert da pessoa no Auther (sem senha) + vínculo `admin` local.
- Migração Alembic `0001` com `memberships`, `conversations`, `messages`, `sessions`, `refresh_tokens`.
- Site em `frontend/` (Vite + React + TS + Tailwind, porta 5176): login, shell com sidebar, inbox, conversa, atendentes (admin).
- `README.md` na raiz e seção 5 em `cursor_instructions/08-OPEN-DECISIONS-AND-GUARDRAILS.md` com os padrões da v1.
- Testes: 36 passando (`pytest`, sem banco e sem Auther). `npm run build` passando.

## 📁 Arquivos criados

- `backend/**` — API, Alembic, testes, `.env.example`, `scripts/generate_jwt_keys.py`
- `frontend/**` — site
- `mobile/.gitkeep` — pasta do app (vazia)
- `README.md`, `.gitignore` — raiz do Helper
- `_logs/2026-12-04_setup-inicial.md` — este log

## ✏️ Arquivos modificados

- `cursor_instructions/08-OPEN-DECISIONS-AND-GUARDRAILS.md` — seção 5 (padrões adotados na v1)
- `cursor_instructions/README.md` — troca da frase "ainda não há código"

## 🗑️ Arquivos removidos

—

## 🔗 Dependências adicionadas

- Backend: fastapi (<0.143), uvicorn, sqlalchemy, psycopg, alembic, pydantic-settings, email-validator, PyJWT[crypto], cryptography, slowapi, httpx, pytest, `opentelemetry-api<1.46`
- Frontend: react, react-router-dom, axios, zustand, lucide-react, tailwindcss, radix (label/slot), cva, clsx, tailwind-merge

## ⚠️ Decisões tomadas

- Sem trava de conversa: qualquer atendente ativo responde; status só `open|resolved`; mensagem em conversa resolvida reabre; sem polling.
- Só transporte web (cookie). Sem DPoP/mobile no Helper por enquanto.
- `agents` também expõe `GET /{id}` e `DELETE` (playbook: 5 rotas por recurso); `conversations` idem (DELETE só admin).
- Papéis em `memberships.role`: `admin` | `agent`; `active=false` revoga sessões.
- Componentes de UI escritos à mão no padrão shadcn (cva + Radix Slot/Label) em `components/ui/`, sem rodar o CLI do shadcn.

## 🐛 Problemas encontrados e soluções

- `opentelemetry-api 1.46.0` quebra o `fastapi` instalado → `opentelemetry-api<1.46` e `fastapi<0.143` no `requirements.txt`.
- Método `list` nos services sombreava o builtin nas anotações → `from __future__ import annotations`.

## 📌 Pendências / próximos passos

- Rodar contra Postgres + Auther reais (não havia nenhum no ambiente; só testes com fakes e geração SQL offline da migração).
- Widget/Ponto, notificações e anexos continuam fora do escopo.
