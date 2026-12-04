# Visão e Escopo — Helper

## 1. Visão

O Helper é a **central interna de atendimento** do ecossistema. Quem está no Sistema Ponto chama pelo balão; quem atende trabalha no site do Helper.

## 2. O que entra neste corte (combinado)

- Plataforma independente, com **subdomínio próprio**.
- Login chamando o **Auther** (fluxo parecido com o do Ponto).
- **Sem** comercialização: sem signup de empresa, sem planos, sem trial.
- **Admin** (estilo Auther) cadastra **atendentes**.
- **Lista de atendimentos abertos**; ao clicar, o atendente conversa com quem chamou no Ponto.
- **Widget / balão** padrão de chat embutido no Sistema Ponto.

## 3. O que não entra neste corte

- WhatsApp / omnichannel.
- Bot ou IA de resposta automática.
- App mobile do Helper (a menos que seja pedido depois).
- Cobrança, planos, “criar minha empresa”.
- Chat interno RH-colaborador como produto separado (pode ser fila futura; não é o núcleo atual).
- Guardar histórico de mensagens no banco do Ponto.

## 4. Atores

| Ator | Onde age | Faz |
|---|---|---|
| **Admin Helper** | Site Helper | Cadastra/remove atendentes; vê atendimentos |
| **Atendente** | Site Helper | Vê abertos, responde, fecha |
| **Solicitante** | Balão no Ponto | Abre conversa e envia mensagens (já autenticado no Ponto) |

O solicitante **não** “entra” no app Helper como área de trabalho. O balão é o canal dele.

## 5. Fluxo feliz (v1)

1. Usuário logado no Ponto abre o balão e envia mensagem.
2. Nasce um atendimento **aberto** no Helper, com contexto da pessoa e da empresa (tenant do Ponto).
3. Atendente vê na lista, abre a conversa e responde.
4. Atendimento pode ser marcado como resolvido/fechado.

## 6. Princípio de produto

**Auther autentica. Helper atende. Ponto só embute o balão.**
