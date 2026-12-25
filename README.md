![Preview do Sistema](images/image.png)

# Gestão de Risco UFSM

[![CI](https://github.com/matheuskotayko/gestao-riscos-ufsm/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/matheuskotayko/gestao-riscos-ufsm/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)
![Django](https://img.shields.io/badge/Django-5.2-092E20)
![React](https://img.shields.io/badge/React-18-61DAFB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Sistema web para gestão e monitoramento de riscos institucionais, atualmente em uso pela **UFSM (Universidade Federal de Santa Maria)**. Permite que gestores de cada setor/unidade cadastrem riscos, avaliem probabilidade e impacto (inerente e residual), definam planos de ação de resposta e acompanhem sua execução ao longo do tempo, enquanto a administração central tem visão consolidada via dashboard, mapa de calor por unidade e exportação de relatórios.

Stack: backend em Django REST Framework, frontend em React (Vite) e banco de dados PostgreSQL, com todo o ambiente orquestrado via Docker Compose.

Documentação completa: [matheuskotayko.github.io/gestao-riscos-ufsm](https://matheuskotayko.github.io/gestao-riscos-ufsm/)

## Sumário

* [Funcionalidades](#funcionalidades)
* [Rodar via Docker Compose](#rodar-via-docker-compose)
* [Fluxo esperado](#fluxo-esperado)
* [Participantes](#participantes)
* [Licença](#licença)

## Funcionalidades

- **Cadastro e gestão de riscos**: evento, causa, consequência, controles atuais e categoria (Operacional, Estratégico, Integridade, Imagem, Financeiro).
- **Matriz de risco 5x5**: probabilidade x impacto calculados automaticamente, com nível inerente e nível residual (pós-mitigação).
- **Planos de ação**: resposta ao risco, status de execução e histórico de alterações por plano.
- **Monitoramento periódico** dos riscos cadastrados, vinculado ao plano de ação.
- **Dashboard e analytics**: estatísticas agregadas e mapa de calor de risco por setor/unidade.
- **Exportação**: relatório gerencial e planilhas em Excel, e ficha individual de risco em PDF.
- **Controle de acesso por setor**: administrador, gestor e gestor administrativo, com autenticação via SIAPE.

## Rodar via Docker Compose

Forma mais rápida de subir o sistema completo (banco, backend e frontend), útil para demonstrações. Requer apenas Docker com suporte a Compose.

```bash
git clone https://github.com/matheuskotayko/gestao-riscos-ufsm.git
cd gestao-riscos-ufsm
docker compose up --build
```

- Frontend: `http://localhost:5173/`
- Backend/API: `http://localhost:8000/`

A cada `docker compose up`, o backend aplica as migrations e roda o `seed_apresentacao`, recriando os dados de demonstração do zero (credenciais em [docs/instalacao.md](docs/instalacao.md#7-popular-dados-de-apresentação-opcional)). Isso é proposital: qualquer alteração feita durante uma simulação é descartada no próximo `up`.

> **Atenção:** os dados e senhas gerados pelo `seed_apresentacao` são exclusivos para demonstração/desenvolvimento. Não usar em ambiente de produção.

Para encerrar:

```bash
docker compose down
```

Para rodar sem Docker (backend e frontend locais, com reload), veja [docs/instalacao.md](docs/instalacao.md).

## Fluxo esperado

1. O backend ficará disponível em `http://localhost:8000/`.
2. O frontend ficará disponível em `http://localhost:5173/`.
3. O banco PostgreSQL subirá pelo Docker em `localhost:5433`.
4. O cadastro de usuários consumirá as unidades/departamentos disponíveis pelo endpoint público `/api/usuarios/setores/`.
5. As principais rotas de autenticação e gestão de riscos ficarão expostas sob `/api/usuarios/` e `/api/riscos/`.

## Participantes

- Enzo Miguel
- Isaac Silva
- Joloano
- Matheus Mello ([@matheuskotayko](https://github.com/matheuskotayko))

## Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE) para o texto completo.
