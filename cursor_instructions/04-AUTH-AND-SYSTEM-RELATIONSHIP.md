# Autenticação e relação entre sistemas — Helper

## 1. Comparativo

| | Auther | Sistema Ponto | Helper |
|---|---|---|---|
| Comercializado | Não | Sim | Não |
| “Criar conta da minha empresa” | Não | Sim | Não |
| Papel | Identidade global | Produto de ponto (SaaS) | Atendimento interno |
| Login | Próprio | Chama Auther | Chama Auther |
| Onde o solicitante fala | — | Balão (widget Helper) | — |
| Onde o agente trabalha | — | — | Site Helper |

O Helper é **irmão interno** do Auther na natureza do produto (ferramenta, não vitrine comercial), e **cliente do Auther** no login, como o Ponto.

---

## 2. Auther

- Fonte da verdade de pessoas e senha.
- Helper não armazena senha.
- Admin/atendente do Helper são pessoas no Auther, com vínculo/papel **no Helper** (membership local do Helper: `admin`, `agent` ou equivalente).

---

## 3. Sem tenant comercial no Helper

- Não há signup público de empresa no Helper.
- Não há planos, trial nem billing no Helper.
- “Empresa” aparece como **contexto** da conversa vinda do Ponto (para o atendente saber quem é o cliente), não como conta que comprou o Helper.

---

## 4. Papéis no Helper (banco do Helper)

| Papel | Quem |
|---|---|
| `admin` | Cadastra atendentes; acesso amplo à operação |
| `agent` (atendente) | Responde conversas |

Solicitante não precisa de membership Helper: autentica-se no Ponto e o widget usa essa sessão para falar com a API do Helper.

---

## 5. Frase-guia

**Auther autentica. Helper atende. Ponto só embute o balão.**
