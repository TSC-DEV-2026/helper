# Decisões abertas e guardrails — Helper

## 1. Finalidade

Assuntos **ainda não fechados**. O Cursor não deve transformar isto em regra definitiva sem nova orientação.

---

## 2. Aberto

1. **Assumir conversa** — qualquer atendente responde na mesma conversa, ou ao abrir ela “fica com” um agente?
2. **Status exatos** — só aberto/resolvido, ou também “em atendimento”, “aguardando cliente”, etc.?
3. **Contrato SSO do widget** — formato do token de curta duração entre Ponto e Helper.
4. **Quem vê o balão no Ponto** — todos os logados, só admin, flag por tenant, plano?
5. **Notificações** — e-mail/push quando chega mensagem nova (para agente e/ou solicitante).
6. **Anexos** — na v1 ou depois.
7. **Tempo real** — WebSocket na v1 ou polling.
8. ~~**Portas / host locais e de produção**~~ — decidido: API **8004**, Vite **5176**, túnel do banco **5435** (Auther 8001/5433, Ponto 8003/5434).
9. **Repo Git** — Helper já tem pasta no workspace; remoto GitHub e fluxo de PR iguais aos outros sistemas, quando for versionar.
10. **Filas** — uma fila só na v1, ou filas por assunto depois?

---

## 3. Guardrails (já combinados — não reabrir sem pedido)

- Helper **não** é comercializado; sem “criar conta da empresa”.
- Mensagens e filas **não** ficam no banco do Ponto.
- Login de admin/atendente passa pelo **Auther**.
- Solicitante entra pelo **balão no Ponto**.
- Nome do produto, por enquanto: **Helper**.

---

## 4. Se uma demanda conflitar com estes documentos

1. Identificar a divergência.
2. Não apagar comportamento/documentação silenciosamente.
3. Pedir confirmação antes de mudar o escopo combinado.

---

## 5. Padrões adotados na v1 do código (podem ser revistos)

Escolhidos para destravar a primeira implementação (`backend/` e `frontend/`). Não fecham as decisões da seção 2; só dizem o que o código faz hoje.

| Item da seção 2 | Padrão na v1 |
|---|---|
| 1. Assumir conversa | **Sem trava.** Qualquer atendente ativo responde. O `assignee_person_id` é rótulo ("Pegar pra mim" / "Soltar") |
| 2. Status | `open` / `resolved` / `closed` (`Aberto` / `Resolvido` / `Encerrado`). Mensagem em `resolved` reabre; `closed` bloqueia até reabrir. Ambos os lados podem encerrar |
| 3. Widget SSO | Ponto chama `POST /internal/widget/sessions` (API key) e o balão usa Bearer `typ=widget` em `/api/v1/widget/*` |
| 4. Quem vê o balão | Só `admin` e `manager` no Sistemaponto |
| 6. Anexos | R2 bucket do Helper; imagens + zip/rar; máx. 10 MB |
| 7. Tempo real | **Polling** (~2,5s na conversa, ~5s na inbox) |
| 8. Portas | API **8004**, Vite **5176**, túnel DB **5435** (Auther 8001/5433, Ponto 8003/5434) |

Papéis locais: `admin` e `agent` (`memberships`, uma linha por pessoa; `active=false` bloqueia login e revoga sessões). O Helper mantém sempre pelo menos um admin ativo.

Criar conversa (`POST /conversations`) está aberto a qualquer membro logado **só para teste**: o solicitante padrão é quem chama, `company_label` é texto livre. Quando o balão do Ponto existir, a criação passa a vir do widget (item 3 da seção 2 continua aberto).
