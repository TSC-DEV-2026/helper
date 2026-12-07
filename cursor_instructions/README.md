# Pacote de Instruções para Cursor — Helper

Este pacote consolida as decisões funcionais do **Helper**, plataforma interna de atendimento (chat).

O nome provisório (e atual) do produto é **Helper**.

## Ordem recomendada de leitura

1. `00-CURSOR-MASTER-INSTRUCTIONS.md`
2. `01-PRODUCT-VISION-AND-SCOPE.md`
3. `02-WEB-ADMIN-SCOPE.md`
4. `03-WIDGET-AND-INTEGRATION.md`
5. `04-AUTH-AND-SYSTEM-RELATIONSHIP.md`
6. `08-OPEN-DECISIONS-AND-GUARDRAILS.md`

## Observação

A stack tecnológica segue o padrão dos outros sistemas do workspace (API FastAPI, site React/Vite, autenticação pelo Auther). Estes documentos definem **produto e comportamento**, não reinventam a stack.

Há código em `backend/` (FastAPI, porta 8001) e `frontend/` (React/Vite, porta 5174); `mobile/` segue vazio. Como rodar: `../README.md`. Padrões adotados na v1: seção 5 do `08-OPEN-DECISIONS-AND-GUARDRAILS.md`.

