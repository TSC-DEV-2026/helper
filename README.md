# Helpr

Atendimento interno (chat de suporte). **Não é comercial**: sem tenants, planos ou cadastro de empresa. O login é pelo **Auther**; o Helpr só guarda o vínculo local (`admin` ou `agent`), as conversas e as mensagens.

Escopo de produto: [`cursor_instructions/`](cursor_instructions/README.md).

| Parte | Pasta | Porta |
|---|---|---|
| API (FastAPI) | `backend/` | 8004 |
| Site (React + Vite) | `frontend/` | 5176 |
| Auther (identidade) | outro repositório | 8001 |
| App | `mobile/` (vazio) | — |

Ainda **não** há widget nem integração com o Sistema Ponto.

## Pré-requisitos

- Python 3.11+ e Node 20+
- PostgreSQL com um banco vazio (ex.: `helpr`) — localmente o `rodar.ps1` abre o túnel na porta **5435**
- **Auther rodando em `http://localhost:8001`**, com uma `AUTHENTICATOR_API_KEY` válida (a mesma chave das rotas `/api/v1/internal` do Auther)

## Atalho local (como Auther / Ponto)

1. Copie `backend/.env.example` → `backend/.env` e preencha
2. Dê dois cliques em `rodar.bat` (ou rode `.\rodar.ps1`)

O atalho pergunta se atualiza o código (`git pull`), sobe o venv, abre o túnel do banco (5435), roda o Alembic, instala o site e sobe API **8004** + Vite **5176**.

## Rodar a API na mão (porta 8004)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env     # edite o .env (abaixo)
alembic upgrade head
uvicorn main:app --reload --port 8004
```

No `.env`:

- `DATABASE_URL` — ex.: `postgresql+psycopg://postgres:postgres@localhost:5435/helpr`
- `AUTHENTICATOR_BASE_URL` / `AUTHENTICATOR_API_KEY` — do Auther
- `JWT_SECRET_KEY` — qualquer segredo; `python scripts/generate_jwt_keys.py` gera `JWT_PRIVATE_KEY`/`JWT_PUBLIC_KEY` (Ed25519). Sem as chaves, em desenvolvimento a API gera um par por processo e as sessões caem a cada reinício
- `SEED_ADMIN_CPF`, `SEED_ADMIN_EMAIL`, `SEED_ADMIN_FULL_NAME` — primeiro admin. Ao subir, a API cria/acha a pessoa no Auther (sem senha) e grava o vínculo `admin`. Se a pessoa **já existe** no Auther com senha, é só entrar com ela; se é nova, ela recebe o convite do Auther por e-mail para definir a senha

Swagger: <http://localhost:8004/docs> (desligado com `ENVIRONMENT=production`).

Testes (sem banco e sem Auther): `pytest` dentro de `backend/`.

## Rodar o site na mão (porta 5176)

```powershell
cd frontend
npm install
npm run dev
```

Abra <http://localhost:5176>. O Vite faz proxy de `/api` para `http://localhost:8004`, então o cookie de sessão fica no mesmo origin. `npm run build` roda o `tsc` e o build de produção.

## Produção (Docker)

Mesmo padrão do Auther, na rede `zioncor-prod_zioncor`:

- `backend/Dockerfile` — API na 8004
- `frontend/Dockerfile` + `nginx.conf` — site com proxy `/api` → `helpr-api:8004`
- `docker-compose.prod.yml`
- `deploy.sh` — `git pull` + build/up + `alembic upgrade head`

No servidor: preencher `backend/.env` de produção e rodar `bash deploy.sh` (quando o repo e o Caddy estiverem ligados).

## Telas

- **Login** — CPF + senha (conferidos no Auther; exige vínculo ativo no Helpr)
- **Atendimentos** — caixa de entrada (abertos / resolvidos / todos), com status, nome, empresa e hora da última mensagem. "Novo atendimento" abre uma conversa de teste (o solicitante é você)
- **Conversa** — mensagens + campo de resposta (Ctrl+Enter envia), botões Resolver/Reabrir e "Atribuir a mim"
- **Atendentes** (só admin) — lista, cadastro (CPF, nome, e-mail, papel) e ativar/desativar

## API (`/api/v1`, envelope `{ data, error }`)

| Rota | Quem |
|---|---|
| `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `POST /auth/logout-all`, `GET /auth/me` | — / sessão |
| `GET/POST /agents`, `GET/PUT/DELETE /agents/{id}` | admin |
| `GET/POST /conversations`, `GET/PUT/DELETE /conversations/{id}` | admin e atendentes (DELETE: admin) |
| `POST /conversations/{id}/messages` | admin e atendentes |
| `GET /meta/resources`, `GET /meta/resources/{name}`, `GET /meta/health` | sessão / público |

Só `GET`, `POST`, `PUT`, `DELETE`. Sessão por cookie HttpOnly + CSRF (`X-CSRF-Token`), igual ao Sistema Ponto, sem `tenant_id` no JWT.

## Notas

- Não há `git init`, commit nem deploy neste scaffold.
- Decisões padrão da v1: ver `cursor_instructions/08-OPEN-DECISIONS-AND-GUARDRAILS.md` (seção 5).
