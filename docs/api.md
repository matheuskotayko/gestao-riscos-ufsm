# API

## Visão geral

O backend expõe uma API REST organizada em dois grandes grupos:

- `/api/usuarios/`
- `/api/riscos/`

O projeto utiliza **Token Authentication** com Django REST Framework. Rotas públicas são apenas login, recuperação de senha e listagem simples de unidades. Todas as demais exigem token valido no header `Authorization: Token <token>`.

---

## Rotas de usuários

### Autenticação

- `POST /api/usuarios/login/`
  - autentica um usuário com `siape` e `senha`;
  - retorna o token de acesso e os dados do usuário;
  - o token vale 12 horas a partir do último login;
  - limite de 10 tentativas por minuto por SIAPE.

- `POST /api/usuarios/logout/`
  - invalida o token, encerrando a sessão em todos os dispositivos.

- `GET /api/usuarios/me/`
  - retorna os dados do usuário autenticado: `uuid`, `siape`, `nome`, `email`, `setores`, `cargo`, `ativo`, `is_superuser` e `sem_equipe_desde`.

- `PATCH /api/usuarios/me/`
  - atualiza e-mail e senha do usuário autenticado; ambos exigem `senha_atual`;
  - ao trocar a senha, as outras sessões são encerradas e a resposta traz um novo `token`;
  - o campo `id_setores` (unidade/departamento) só pode ser alterado pelo superusuário; gestores comuns não podem trocar o próprio setor via este endpoint.

---

### Cadastro de gestores (restrito a superusuário)

- `POST /api/usuarios/registro/`
  - cria um novo gestor no sistema;
  - **requer autenticação e perfil superusuário**;
  - payload: `siape`, `nome`, `email`, `senha`, `id_setores`, `cargo`;
  - campo `cargo`: `"gestor"` (padrão) ou `"gestor_adm"`;
  - retorna os dados do usuário criado (sem token).

---

### Gestão administrativa de usuários (superusuário only)

- `GET /api/usuarios/gestores/`
  - lista todos os usuários cadastrados (ativos e inativos);
  - suporta busca por `search` (nome, SIAPE ou e-mail) e paginação.

- `DELETE /api/usuarios/gestores/{uuid}/`
  - **soft delete**: desativa o usuário (ativo=False) sem remover do banco;
  - não é permitido desativar superusuários ou a própria conta.

- `POST /api/usuarios/gestores/{uuid}/reativar/`
  - reativa um usuário previamente desativado.

---

### Unidades e equipe

- `GET /api/usuarios/setores/`
  - lista as unidades/departamentos disponiveis;
  - endpoint público e somente leitura, não exige autenticação.

- `PATCH /api/usuarios/setores/{id}/`
  - edita os dados de uma unidade;
  - **requer superusuário**.

- `GET /api/usuarios/setores/admin/`
  - listagem administrativa completa com busca, filtros e paginação;
  - requer superusuário.

#### Parâmetros de filtro — `GET /api/usuarios/setores/admin/`

| Parâmetro   | Tipo   | Descrição                                 |
|-------------|--------|-------------------------------------------|
| `search`    | string | Busca por nome, sigla ou label da unidade |
| `centro`    | string | Filtra pelo campo `sigla_centro`          |
| `tipo`      | string | Filtra pelo campo `tipo_unidade`          |
| `incluir_inativas` | bool | `true` inclui unidades desativadas  |
| `page`      | int    | Número da página (default: 1)             |
| `page_size` | int    | Itens por página (default: 20)            |

- `GET /api/usuarios/setores/{id}/membros/`
  - lista os membros vinculados ao setor.

- `POST /api/usuarios/setores/{id}/adicionar_membro/`
  - adiciona um usuário ao setor pelo `siape`;
  - **requer `gestor_adm` da própria unidade ou superusuário**;
  - ao adicionar, limpa o campo `sem_equipe_desde` do usuário adicionado.

- `POST /api/usuarios/setores/{id}/remover_membro/`
  - remove um usuário do setor;
  - **requer `gestor_adm` da própria unidade ou superusuário**;
  - se o usuário ficar sem nenhum setor, registra `sem_equipe_desde` com a data/hora atual; após 7 dias sem setor, o acesso é bloqueado automaticamente.

---

### Recuperação de senha

- `POST /api/usuarios/recuperar-senha/enviar/`
  - envia o código de recuperação para o e-mail informado;
  - a resposta é a mesma para e-mails não cadastrados;
  - limite de 10 envios por hora por e-mail.

- `POST /api/usuarios/recuperar-senha/validar/`
  - valida o código recebido (expira em 1 minuto).

- `POST /api/usuarios/recuperar-senha/redefinir/`
  - redefine a senha com o código validado e encerra as sessões abertas;
  - recusa senhas curtas, comuns ou só com números;
  - `validar/` e `redefinir/` compartilham o limite de 20 tentativas por hora por e-mail.

---

## Rotas de riscos

### Estrutura estratégica (PDI)

Rotas somente leitura.

- `GET /api/riscos/desafios/`
  - lista os desafios do PDI.

- `GET /api/riscos/objetivos/`
  - lista os objetivos do PDI; filtrados por desafio no frontend.

- `GET /api/riscos/macroprocessos/`
  - lista os macroprocessos vinculáveis a um risco.

---

### Planos de risco (CRUD principal)

- `GET /api/riscos/planos/`
  - lista os planos de risco ativos com suporte a filtros, busca e paginação;
  - superusuários podem incluir registros desativados com `?incluir_inativos=true`.

- `POST /api/riscos/planos/`
  - cria um novo plano de risco (apenas para setores do usuário).

- `GET /api/riscos/planos/{uuid}/`
  - retorna um plano específico com todos os detalhes.

- `PATCH /api/riscos/planos/{uuid}/`
  - atualiza campos de um plano existente (apenas do setor do usuário).

- `DELETE /api/riscos/planos/{uuid}/`
  - **soft delete**: desativa o plano (ativo=False) e propaga a desativação para PlanoAcao e Monitoramento vinculados;
  - o registro permanece no banco e pode ser consultado por superusuários.

- `POST /api/riscos/planos/{uuid}/duplicar/`
  - cria uma cópia do plano de risco, sem os planos de ação;
  - retorna o novo plano com seu próprio UUID.

- `GET /api/riscos/planos/{uuid}/historico/`
  - retorna o histórico de alterações do plano em ordem cronológica decrescente;
  - cada entrada contém `usuario_nome`, `data_hora` e `descricao` da ação realizada.

#### Parâmetros de filtro — `GET /api/riscos/planos/`

| Parâmetro          | Tipo    | Descrição                                                                  |
|--------------------|---------|----------------------------------------------------------------------------|
| `search`           | string  | Busca por evento, causa, consequência, macroprocesso, objetivo e responsável |
| `setor`            | int     | Filtra pelo ID da unidade/setor                                            |
| `categoria`        | string  | Filtra pela categoria do risco                                             |
| `data_inicio`      | date    | Filtra planos com data de início >= valor (ISO)                            |
| `data_fim`         | date    | Filtra planos com data de fim <= valor (ISO)                               |
| `ordenacao`        | string  | `asc`, `desc`, `nivel_asc`, `nivel_desc`, `prazo_asc` ou `prazo_desc`     |
| `page`             | int     | Número da página                                                           |
| `incluir_inativos` | boolean | `true` para incluir desativados (somente superusuário)                     |

---

### Dashboard gerencial

- `GET /api/riscos/planos/dashboard/`
  - retorna dados consolidados do sistema para exibição na dashboard.

#### Parâmetros de filtro — `GET /api/riscos/planos/dashboard/`

| Parâmetro     | Tipo   | Descrição                          |
|---------------|--------|------------------------------------|
| `setor`       | int    | Filtra dados pelo ID da unidade    |
| `data_inicio` | date   | Filtra planos a partir dessa data  |
| `data_fim`    | date   | Filtra planos até essa data        |
| `search`      | string | Busca textual sobre os planos      |

---

### Mapa de riscos (analytics)

- `GET /api/riscos/planos/mapa-analytics/`
  - retorna dados analíticos para o mapa de riscos.

#### Parâmetros de filtro — `GET /api/riscos/planos/mapa-analytics/`

| Parâmetro   | Tipo   | Descrição                      |
|-------------|--------|--------------------------------|
| `setor`     | int    | Filtra pelo ID da unidade      |
| `categoria` | string | Filtra pela categoria do risco |

---

### Estatísticas resumidas

- `GET /api/riscos/planos/estatisticas/`
  - retorna contagens rápidas de riscos por nível.

---

### Exportações

- `GET /api/riscos/planos/exportar-excel/`
  - exporta a lista filtrada de planos em formato Excel (`.xlsx`); aceita os mesmos parâmetros de filtro da listagem.

- `GET /api/riscos/planos/exportar-relatorio/`
  - exporta um relatório gerencial consolidado em formato PDF, com distribuição por categoria, unidade e nível de risco.

- `GET /api/riscos/planos/{uuid}/exportar-excel/`
  - exporta o plano individual em formato Excel.

- `GET /api/riscos/planos/{uuid}/exportar-pdf/`
  - exporta o plano individual em formato PDF.

---

### Planos de ação e monitoramentos

- `GET|POST /api/riscos/acoes/`
  - lista e cria planos de ação vinculados a um risco;
  - suporta filtro `?risco=<uuid>` para retornar apenas as ações de um plano específico;
  - no payload de criação, o campo `risco` aceita o UUID do risco (não o ID interno);
  - campo `progresso` (0–100): informado pelo gestor; vira 100 quando o status passa a `Concluída`.

- `GET|PATCH|DELETE /api/riscos/acoes/{id}/`
  - detalha, atualiza ou desativa (soft delete) um plano de ação.

- `GET|POST /api/riscos/monitoramentos/`
  - lista e cria registros de monitoramento;
  - suporta filtro `?risco=<uuid>` para retornar apenas os monitoramentos de um plano específico;
  - no payload de criação, o campo `risco` aceita o UUID do risco (não o ID interno).

- `GET|PATCH|DELETE /api/riscos/monitoramentos/{id}/`
  - detalha, atualiza ou desativa (soft delete) um monitoramento.

---

## Observações importantes

- a listagem de unidades (`/api/usuarios/setores/`) é pública e não exige autenticação;
- o cadastro de novos usuários (`/api/usuarios/registro/`) exige superusuário — não há auto-cadastro público;
- adicionar e remover membros de equipe exige `gestor_adm` da própria unidade ou superusuário;
- operações `DELETE` nos recursos de riscos são **soft delete**: os dados permanecem no banco marcados como `ativo=False`;
- campos `nivel_risco` e `nivel_residual` são calculados automaticamente pelo backend no `save()` do model;
- riscos e usuários são identificados por `uuid` nas URLs, para não expor uma sequência previsível;
- a edição de riscos respeita o vínculo do usuário com a unidade correspondente (permissão `PertenceAoSetorDoRisco`);
- gestores sem setor há mais de 7 dias têm o acesso bloqueado automaticamente; o campo `sem_equipe_desde` na resposta de `/api/usuarios/me/` indica quando o bloqueio começará.
