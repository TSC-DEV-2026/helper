# Autenticação e relação entre sistemas — Helpr

## 1. Comparativo

| | Auther | Sistema Ponto | Helpr |
|---|---|---|---|
| Comercializado | Não | Sim | Não |
| “Criar conta da minha empresa” | Não | Sim | Não |
| Papel | Identidade global | Produto de ponto (SaaS) | Atendimento interno |
| Login | Próprio | Chama Auther | Chama Auther |
| Onde o solicitante fala | — | Balão (widget Helpr) | — |
| Onde o agente trabalha | — | — | Site Helpr |

O Helpr é **irmão interno** do Auther na natureza do produto (ferramenta, não vitrine comercial), e **cliente do Auther** no login, como o Ponto.

---

## 2. Auther

- Fonte da verdade de pessoas e senha.
- Helpr não armazena senha.
- Admin/atendente do Helpr são pessoas no Auther, com vínculo/papel **no Helpr** (membership local do Helpr: `admin`, `agent` ou equivalente).

---

## 3. Sem tenant comercial no Helpr

- Não há signup público de empresa no Helpr.
- Não há planos, trial nem billing no Helpr.
- “Empresa” aparece como **contexto** da conversa vinda do Ponto (para o atendente saber quem é o cliente), não como conta que comprou o Helpr.

---

## 4. Papéis no Helpr (banco do Helpr)

| Papel | Quem |
|---|---|
| `admin` | Cadastra atendentes; acesso amplo à operação |
| `agent` (atendente) | Responde conversas |

Solicitante não precisa de membership Helpr: autentica-se no Ponto e o widget usa essa sessão para falar com a API do Helpr.

---

## 5. Frase-guia

**Auther autentica. Helpr atende. Ponto só embute o balão.**
