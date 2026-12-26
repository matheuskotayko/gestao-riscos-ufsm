# Testes

## Visão geral

O projeto possui uma base de testes automatizados no backend (Pytest) e no frontend (Vitest). As seções abaixo detalham a suite do backend. Para deixar a organização mais clara, a suite agora está separada por **tipo de teste**:

- **testes unitários**
- **testes de componente**
- **testes de integração**

Essa divisão facilita a leitura técnica, a documentação acadêmica e a futura evolução da pipeline.

## Ferramentas utilizadas

- **Pytest**: execução e organização da suite
- **Pytest-Django**: integração com o ambiente Django
- **Pytest-Cov**: geração de cobertura
- **Django REST Framework APIClient**: validação dos endpoints REST
- **call_command** do Django: execução de comandos de management em testes de seed

## Estrutura atual

Os testes agora ficam centralizados na pasta raiz `backend/tests/`:

```text
backend/tests/
  unit/
    usuarios/
    riscos/
  component/
    usuarios/
    riscos/
  integration/
```

Arquivos atualmente presentes:

### Unitários

- `backend/tests/unit/usuarios/test_models.py`
- `backend/tests/unit/usuarios/test_serializers.py`
- `backend/tests/unit/usuarios/test_importacao_unidades.py`
- `backend/tests/unit/riscos/test_models.py`
- `backend/tests/unit/riscos/test_seed_data.py`
- `backend/tests/unit/riscos/test_serializers.py`
- `backend/tests/unit/riscos/test_exporters.py`

### Componentes

- `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`
- `backend/tests/component/usuarios/test_normalizar_setores_legados.py`
- `backend/tests/component/usuarios/test_views.py`
- `backend/tests/component/riscos/test_views.py`
- `backend/tests/component/riscos/test_entradas_invalidas.py`
- `backend/tests/component/usuarios/test_sessao_e_senha.py`
- `backend/tests/component/test_permissoes_escrita.py`

### Integração

- `backend/tests/integration/test_dashboard_fluxo_risco.py`
- `backend/tests/integration/test_mapa_fluxo_risco.py`
- `backend/tests/integration/test_exportacoes_fluxo.py`
- `backend/tests/integration/test_gerencial_fluxo.py`
- `backend/tests/integration/test_recuperacao_senha_fluxo.py`

## Fixtures compartilhadas

Para reduzir repetição e facilitar a manutenção, a suite agora possui fixtures compartilhadas em:

- `backend/tests/conftest.py`

As fixtures principais hoje são:

- `api_client`
- `setor_oficial`
- `setor_secundario`
- `usuario_gestor`
- `usuario_superuser`
- `usuario_outro_setor`
- `desafio_padrao`
- `objetivo_padrao`
- `macroprocesso_padrao`
- `risco_basico`
- `risco_com_plano`
- `risco_com_monitoramento`

## Testes unitários

Os testes unitários validam comportamentos isolados de classes, métodos e regras pequenas de domínio.

### Arquivos classificados como unitários

- `backend/tests/unit/usuarios/test_models.py`
- `backend/tests/unit/riscos/test_models.py`
- `backend/tests/unit/riscos/test_seed_data.py`

### O que está coberto como teste unitário

#### `backend/tests/unit/usuarios/test_models.py`

- criação de `Setor`
- geração de `label_curto` e `label_completo`
- criação de usuário comum
- validação de erro ao criar usuário sem SIAPE
- validação de erro ao criar superusuário com flags inconsistentes
- criação válida de superusuário

#### `backend/tests/unit/usuarios/test_serializers.py`

- criação de usuário por serializer com vínculo de unidade
- atualização parcial de perfil
- validação da senha atual
- validação da confirmação de senha
- aplicação correta de nova senha

#### `backend/tests/unit/usuarios/test_importacao_unidades.py`

- retorno do caminho padrão do csv oficial
- falha quando o arquivo não existe
- falha quando faltam campos obrigatórios
- ignorar linhas incompletas
- atualização de unidade oficial já existente

#### `backend/tests/unit/riscos/test_models.py`

- cálculo automático de `nivel_risco`
- cálculo automático de `nivel_residual`
- criação de `PlanoAcao`
- criação de `Monitoramento`
- representações textuais básicas dos modelos relacionados
- soft delete: risco permanece no banco com ativo=False após delete()
- soft delete: risco some do queryset padrão após delete()
- soft delete em cascata: PlanoAcao e Monitoramento desativados junto com o Risco

#### `backend/tests/unit/riscos/test_seed_data.py`

- presença dos desafios PDI iniciais
- presença dos macroprocessos iniciais
- presença dos objetivos PDI iniciais
- relação esperada entre objetivo e desafio

#### `backend/tests/unit/riscos/test_serializers.py`

- serialização dos detalhes relacionados do risco
- criação de risco com payload válido
- rejeição de categoria inválida
- rejeição de campo obrigatório ausente
- rejeição de probabilidade ou impacto fora do intervalo 1-5
- `TestPlanoAcaoSerializerUUID`: criação de PlanoAcao com UUID do risco no campo `risco`; rejeição de UUID inválido
- `TestMonitoramentoSerializerUUID`: criação de Monitoramento com UUID do risco no campo `risco`; rejeição de UUID inválido

#### `backend/tests/unit/riscos/test_exporters.py`

- comportamento dos helpers internos de exportação
- exportação da lista em Excel
- exportação do plano individual em Excel
- exportação do plano individual em PDF

## Testes de componente

Nesta documentação, estamos tratando como **testes de componente** aqueles que validam um módulo funcional do sistema em uma camada específica, normalmente um endpoint, view ou comando.

### Arquivos classificados como testes de componente

- `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`
- `backend/tests/component/usuarios/test_normalizar_setores_legados.py`
- `backend/tests/component/usuarios/test_views.py`
- `backend/tests/component/riscos/test_views.py`

### O que está coberto como teste de componente

#### `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`

- execução do comando `importar_unidades_ufsm`
- importação de unidades oficiais com os metadados da UFSM
- geração correta de labels curto e completo
- idempotência da importação
- desativação opcional de setores legados

#### `backend/tests/component/usuarios/test_normalizar_setores_legados.py`

- localização da unidade oficial equivalente para um setor legado
- remapeamento de vínculos antigos de usuário para unidade oficial
- remapeamento de riscos antigos para unidades oficiais equivalentes

#### `backend/tests/component/usuarios/test_views.py`

- login
- registro de novo usuário (restrito a superusuário)
- leitura de perfil autenticado
- atualização de perfil
- envio, validação e redefinição de senha
- listagem pública de setores
- listagem administrativa de unidades da UFSM exclusiva para superusuário
- listagem de membros por setor
- adição e remoção de membros da equipe (restrito a gestor_adm)
- bloqueio de registro para não autenticado e gestor comum
- listagem administrativa de usuários (superusuário)
- soft delete e reativação de usuário pelo admin
- bloqueio de desativação de superusuário

#### `backend/tests/component/riscos/test_views.py`

- leitura de riscos por gestores de setores diferentes
- bloqueio de edição indevida
- bloqueio de criação em setor não vinculado
- verificação da permissão `PertenceAoSetorDoRisco`
- paginação da listagem de planos
- filtros por setor
- busca textual expandida (evento, causa, consequência, macroprocesso, objetivo, responsável)
- ordenação estável de objetivos e macroprocessos
- ordenação por nível de risco e prazo
- exportação para Excel
- exportação para PDF
- dados consolidados da dashboard com filtros por setor e período
- dados analíticos da dashboard e do mapa de riscos
- soft delete: DELETE retorna 204 e mantém registro com ativo=False
- soft delete: risco desativado retorna 404 para gestores
- superusuário ve riscos desativados com `?incluir_inativos=true`
- `TestRiscoSerializerCamposComputados`: campos `nivel_risco` e `nivel_residual` calculados e expostos no serializer
- `TestPlanoAcaoAutoProgresso`: campo `progresso` vira 100 ao concluir a ação
- `TestDuplicarRisco`: endpoint `POST /{uuid}/duplicar/` cria cópia do risco sem planos de ação; retorna UUID distinto do original
- `TestHistoricoPlano`: endpoint `GET /{uuid}/historico/` retorna entradas em ordem decrescente; registra histórico na criação e edição do plano
- `TestMonitoramentoViewSet`: criação e listagem de monitoramentos com filtro por UUID do risco; campo `risco` aceita UUID
- `TestPlanoAcaoFiltroUUID`: filtro `?risco=<uuid>` retorna apenas ações do risco informado; UUID inexistente retorna lista vazia
- `TestBuscaExpandidaEOrdenacao`: busca por macroprocesso, objetivo e responsável; ordenação por `nivel_asc`, `nivel_desc`, `prazo_asc` e `prazo_desc`
- `TestExportarRelatorioGerencial`: endpoint `GET /exportar-relatorio/` retorna PDF com Content-Type correto

## Testes de integração

Os testes de integração verificam a comunicação entre mais de uma camada do sistema, por exemplo:

- requisição HTTP -> view -> serializer -> model -> banco
- comando de management -> model -> banco
- regra de negócio + autenticação + permissão + persistência

### Arquivos atuais de integração

Hoje a pasta de integração já possui arquivos reais:

- `backend/tests/integration/test_dashboard_fluxo_risco.py`
- `backend/tests/integration/test_mapa_fluxo_risco.py`
- `backend/tests/integration/test_exportacoes_fluxo.py`
- `backend/tests/integration/test_gerencial_fluxo.py`
- `backend/tests/integration/test_recuperacao_senha_fluxo.py`

### O que estes testes cobrem

- criação de risco e reflexo na dashboard
- criação de risco e reflexo no mapa de riscos
- exportação de plano individual em PDF e Excel
- fluxo completo de recuperação de senha

### Relação com os testes de componente

Mesmo com a nova pasta de integração, parte dos testes de componente ainda cobre integração de fato, especialmente:

- `backend/tests/component/usuarios/test_views.py`
- `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`
- `backend/tests/component/usuarios/test_normalizar_setores_legados.py`
- `backend/tests/component/riscos/test_views.py`

## Como executar os testes

Com o ambiente virtual ativo e as dependências instaladas, a partir de `backend/`:

```bash
cd backend
python -m pytest
```

Para cobertura:

```bash
python -m pytest --cov=. --cov-report=term-missing
```

Como a suite agora está centralizada em `backend/tests/`, o `pytest` usa essa pasta como ponto principal de descoberta.

Para os testes do frontend, a partir de `frontend/`:

```bash
npm run test:run
```

## Automação no GitHub Actions

Os testes também são executados pela workflow:

```text
.github/workflows/ci.yml
```

Essa automação:

- executa em `push`
- executa em `pull_request`
- sobe um PostgreSQL para testes
- instala dependências
- aplica migrations
- executa `pytest`
- executa lint, testes e build do frontend

## Observações finais

- os testes de frontend ficam em `frontend/src/`, ao lado dos arquivos testados (`*.test.js` e `*.test.jsx`)
- a estrutura física agora possui testes reais em `backend/tests/integration/` e está pronta para crescer por fluxo
