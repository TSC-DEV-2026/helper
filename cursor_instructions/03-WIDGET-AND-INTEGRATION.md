# Widget (balão) e integração com o Sistema Ponto

## 1. Ideia

O Helper é **independente** (subdomínio próprio). Dentro do Sistema Ponto existe a opção do **balãozinho de chat**, padrão de atendimento.

O Ponto não implementa o produto de chat. Ele **carrega o canal** (widget) que fala com a API do Helper.

---

## 2. Responsabilidades

| Peça | Responsável |
|---|---|
| Inbox, mensagens, atendentes, admin | Helper |
| Exibir o balão para quem está logado | Sistema Ponto |
| Identidade (CPF/senha, person_id) | Auther |

---

## 3. Comportamento do balão (v1 desejado)

- Flutuante, abrir / minimizar.
- Usuário já autenticado no Ponto: não pedir login de novo no chat.
- Enviar e receber mensagens de texto.
- A conversa fica registrada no Helper.

Anexos, indicadores de digitação e push ficam para depois, salvo pedido explícito.

---

## 4. Contexto enviado ao Helper

Quando o balão abre ou envia a primeira mensagem, o Helper precisa saber **quem** está falando. O combinado até agora:

- identificação da pessoa (`person_id` do Auther);
- contexto da empresa/sessão do Ponto (tenant), para o atendente ver de qual empresa veio o chamado.

A forma exata do token de curta duração / SSO entre Ponto e Helper ainda pode ser detalhada na implementação; o princípio é: **sessão do Ponto → Helper sem novo cadastro**.

---

## 5. O que não fazer

- Iframe pesado da inbox inteira do Helper dentro do Ponto.
- Tabelas de mensagem no banco do Ponto.
- Tratar o Helper como rota interna `/chat` do monólito do Ponto.

---

## 6. Evolução possível (não comprometida)

- O mesmo widget em outros sistemas do ecossistema.
- Site institucional com balão (aí o auth pode ser outro fluxo).
