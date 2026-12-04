# Escopo do site Helper (admin e atendentes)

## 1. Finalidade

O site no subdomínio do Helper é a superfície de **administração e operação do atendimento**.

Não é a superfície do solicitante (isso é o balão no Ponto).

---

## 2. Login

- Tela de login com aspecto parecido ao do Sistema Ponto.
- A senha é conferida no **Auther**.
- Não há “criar conta da minha empresa”.
- Quem entra é admin ou atendente já autorizado no Helper.

---

## 3. Admin

Papel parecido com o admin do Auther, no domínio do atendimento:

- cadastrar atendentes;
- remover ou desativar atendentes;
- ver a operação (lista de atendimentos).

Não gerencia planos, billing nem tenants comerciais.

---

## 4. Atendente

- Ver lista de **atendimentos abertos**.
- Abrir um atendimento e **conversar** com a pessoa que chamou pelo Ponto.
- Encerrar / marcar como resolvido (detalhe de status finos pode evoluir).

### Lista de abertos (mínimo útil)

Em cada item, quando disponível:

- nome da pessoa;
- empresa (contexto do tenant do Ponto);
- trecho / última mensagem;
- horário;
- status (ex.: aberto, em atendimento, resolvido).

---

## 5. Fora do site Helper nesta fase

- Configuração visual do balão no Ponto (pode ser flag simples no Ponto depois).
- Cadastro público.
- Relatórios avançados, SLA, CSAT.
