![Dashboard do sistema com planos de risco cadastrados](images/portfolio/1-dashboard.png)

# Gestão de Risco UFSM

> Sistema web em que gestores da **Universidade Federal de Santa Maria** registram os riscos da sua unidade, definem como tratá-los e acompanham a execução, enquanto a administração enxerga toda a instituição em um só painel. Em uso pela UFSM.

[![CI](https://github.com/matheuskotayko/gestao-riscos-ufsm/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/matheuskotayko/gestao-riscos-ufsm/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)](backend/requirements.txt)
[![Django](https://img.shields.io/badge/Django-5.2-092E20)](backend/requirements.txt)
[![React](https://img.shields.io/badge/React-18-61DAFB)](frontend/package.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[Documentação completa](https://matheuskotayko.github.io/gestao-riscos-ufsm/)** · [Como rodar](#como-rodar) · [Arquitetura](#como-funciona)

## Por que existe

- **Compara o risco antes e depois do controle.** Cada risco tem um nível inerente e um residual (probabilidade × impacto, de 1 a 5), calculados pelo backend.
- **Todo risco pode virar ação.** O plano define resposta, responsável, prazo e progresso, e os monitoramentos registram o que aconteceu depois.
- **Cada unidade cuida do que é seu.** Todos os gestores consultam os riscos, mas a API só aceita alterações de quem está vinculado à unidade.
- **Parte da estrutura real da universidade.** As unidades vêm da base oficial da UFSM, e os riscos se ligam aos objetivos do Plano de Desenvolvimento Institucional (PDI).

## Telas

**Matriz de riscos.** Mostra quantos riscos há em cada combinação de probabilidade e impacto, depois dos controles.

![Matriz 5x5 com 26 riscos distribuídos por probabilidade e impacto](images/portfolio/2-matriz-5x5.png)

| Matriz filtrada por unidade | Avaliação no cadastro de um risco |
|---|---|
| ![Matriz de riscos do Centro de Ciências Rurais](images/portfolio/3-mapa-por-unidade.png) | ![Etapa de avaliação, com risco inerente 20 e residual 8](images/portfolio/4-cadastro-de-risco.png) |

<sub>Dados fictícios.</sub>

## Funcionalidades

| Área | O que faz |
|---|---|
| Planos de risco | Cadastro, edição, duplicação, busca, filtros e histórico de alterações |
| Tratamento | Ações para mitigar, evitar, transferir ou aceitar o risco, com alerta de prazo |
| Monitoramento | Registro de resultados, análise crítica e próximas ações |
| Dashboard | Totais, riscos críticos e tratamentos ativos, com filtro por unidade e período |
| Mapa de riscos | Matriz 5×5 e unidades com maior pontuação |
| Exportação | Lista em Excel, plano individual em Excel ou PDF e relatório gerencial em PDF |

### Perfis de acesso

| Perfil | Pode |
|---|---|
| **Gestor** | Consultar todos os riscos e gerenciar os das unidades a que está vinculado |
| **Gestor administrador** | O mesmo que o gestor, mais adicionar e remover membros da própria unidade |
| **Administrador** | Gerenciar usuários e unidades e ver o painel geral |

## Como funciona

```text
Navegador ──> React + Vite ──/api──> Django REST Framework ──> PostgreSQL
                                          │
                                          ├──> Excel (openpyxl)
                                          └──> PDF (ReportLab)
```

O login usa a matrícula SIAPE e devolve um token, enviado pelo frontend nas chamadas seguintes. Regras de permissão e cálculo de risco ficam no backend. No Docker, o Nginx entrega o frontend e repassa `/api` ao Gunicorn. Mais detalhes em [Arquitetura](docs/arquitetura.md).

### Segurança

- **Permissões no servidor:** cada gravação confere o perfil e o vínculo do usuário com a unidade.
- **Sessões curtas:** o token vale 12 horas a partir do login, e sair ou trocar a senha o invalida.
- **Força bruta:** o login da API e a recuperação de senha têm limite de tentativas por conta. O painel `/admin/` do Django não tem esse limite e não deve ficar exposto na internet.
- **Seguro por padrão:** sem `SECRET_KEY` o backend não inicia, e `DEBUG` vem desligado.

## Como rodar

Requer Docker com suporte a Compose e as portas 5173, 8000 e 5433 livres.

```bash
git clone https://github.com/matheuskotayko/gestao-riscos-ufsm.git
cd gestao-riscos-ufsm
docker compose up --build
```

Acesse `http://localhost:5173` e entre com um dos usuários de demonstração. A senha de todos é `12345678`.

| Perfil | SIAPE |
|---|---|
| Administrador | `9108567` |
| Gestor administrador | `6047192` |

> **Atenção:** este ambiente é só para demonstração. A cada início do backend, os usuários e riscos são **apagados** e recriados com dados fictícios (`SEED_DEMO`). Não use este Compose, nem essas credenciais, em produção.

Para encerrar, rode `docker compose down`. Para rodar o backend e o frontend sem Docker, siga o [guia de instalação](docs/instalacao.md).

## Configuração

O backend lê as variáveis do ambiente ou de um `.env` na raiz. O modelo está em [.env.example](.env.example).

| Variável | Padrão | Uso |
|---|---|---|
| `SECRET_KEY` | nenhum | Chave do Django. **Obrigatória** quando `DEBUG=False` |
| `DEBUG` | `False` | `True` só em desenvolvimento |
| `ALLOWED_HOSTS` | vazio | Domínios aceitos, separados por vírgula. **Obrigatória** em produção |
| `CORS_ALLOWED_ORIGINS` | vazio | Origens externas que podem chamar a API, separadas por vírgula |
| `SEED_DEMO` | desligado | `true` recria os dados fictícios no Docker, **apagando os atuais** |
| `DATABASE_NAME`, `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT` | PostgreSQL local | Conexão com o banco |
| `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | e-mail impresso no terminal | Envio do código de recuperação de senha |

## Estrutura

```text
backend/
  gestao_risco/   configurações e rotas principais
  usuarios/       autenticação, perfis, unidades e equipes
  riscos/         riscos, ações, monitoramentos, análises e exportações
  tests/          testes unitários, de componente e de integração
frontend/src/
  pages/          telas
  components/     componentes compartilhados
  context/        sessão, tema e avisos
docs/             documentação publicada com MkDocs
```

## Testes

A CI roda lint e testes do backend e do frontend a cada push na `main`. Com o [ambiente local](docs/instalacao.md) pronto:

```bash
# em backend/
python -m pytest
python -m ruff check .
```

```bash
# em frontend/
npm run lint
npm run test:run
npm run build
```

## Documentação

- **Uso:** [instalação](docs/instalacao.md) e [casos de uso](docs/exemplos-casos-de-uso.md)
- **Desenvolvimento:** [arquitetura](docs/arquitetura.md), [API](docs/api.md), [banco de dados](docs/banco-de-dados.md), [frontend](docs/frontend.md) e [testes](docs/testes.md)
- **Design:** [protótipo e telas](docs/design-prototipo.md)

## Participantes

- Enzo Miguel
- Isaac Silva
- Joloano
- Matheus Mello ([@matheuskotayko](https://github.com/matheuskotayko))

## Licença

MIT. Veja [LICENSE](LICENSE).
