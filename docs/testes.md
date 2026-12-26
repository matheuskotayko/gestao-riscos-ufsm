# Testes

## Visao geral

O projeto possui uma base de testes automatizados no backend (Pytest) e no frontend (Vitest). As secoes abaixo detalham a suite do backend. Para deixar a organizacao mais clara, a suite agora esta separada por **tipo de teste**:

- **testes unitarios**
- **testes de componente**
- **testes de integracao**

Essa divisao facilita a leitura tecnica, a documentacao academica e a futura evolucao da pipeline.

## Ferramentas utilizadas

- **Pytest**: execucao e organizacao da suite
- **Pytest-Django**: integracao com o ambiente Django
- **Pytest-Cov**: geracao de cobertura
- **Django REST Framework APIClient**: validacao dos endpoints REST
- **call_command** do Django: execucao de comandos de management em testes de seed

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

### Unitarios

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

### Integracao

- `backend/tests/integration/test_dashboard_fluxo_risco.py`
- `backend/tests/integration/test_mapa_fluxo_risco.py`
- `backend/tests/integration/test_exportacoes_fluxo.py`
- `backend/tests/integration/test_gerencial_fluxo.py`
- `backend/tests/integration/test_recuperacao_senha_fluxo.py`

## Fixtures compartilhadas

Para reduzir repeticao e facilitar a manutencao, a suite agora possui fixtures compartilhadas em:

- `backend/tests/conftest.py`

As fixtures principais hoje sao:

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

## Testes unitarios

Os testes unitarios validam comportamentos isolados de classes, metodos e regras pequenas de dominio.

### Arquivos classificados como unitarios

- `backend/tests/unit/usuarios/test_models.py`
- `backend/tests/unit/riscos/test_models.py`
- `backend/tests/unit/riscos/test_seed_data.py`

### O que esta coberto como teste unitario

#### `backend/tests/unit/usuarios/test_models.py`

- criacao de `Setor`
- geracao de `label_curto` e `label_completo`
- criacao de usuario comum
- validacao de erro ao criar usuario sem SIAPE
- validacao de erro ao criar superusuario com flags inconsistentes
- criacao valida de superusuario

#### `backend/tests/unit/usuarios/test_serializers.py`

- criacao de usuario por serializer com vinculo de unidade
- atualizacao parcial de perfil
- validacao da senha atual
- validacao da confirmacao de senha
- aplicacao correta de nova senha

#### `backend/tests/unit/usuarios/test_importacao_unidades.py`

- retorno do caminho padrao do csv oficial
- falha quando o arquivo nao existe
- falha quando faltam campos obrigatorios
- ignorar linhas incompletas
- atualizacao de unidade oficial ja existente

#### `backend/tests/unit/riscos/test_models.py`

- calculo automatico de `nivel_risco`
- calculo automatico de `nivel_residual`
- criacao de `PlanoAcao`
- criacao de `Monitoramento`
- representacoes textuais basicas dos modelos relacionados
- soft delete: risco permanece no banco com ativo=False apos delete()
- soft delete: risco some do queryset padrao apos delete()
- soft delete em cascata: PlanoAcao e Monitoramento desativados junto com o Risco

#### `backend/tests/unit/riscos/test_seed_data.py`

- presenca dos desafios PDI iniciais
- presenca dos macroprocessos iniciais
- presenca dos objetivos PDI iniciais
- relacao esperada entre objetivo e desafio

#### `backend/tests/unit/riscos/test_serializers.py`

- serializacao dos detalhes relacionados do risco
- criacao de risco com payload valido
- rejeicao de categoria invalida
- rejeicao de campo obrigatorio ausente
- rejeicao de probabilidade ou impacto fora do intervalo 1-5
- `TestPlanoAcaoSerializerUUID`: criacao de PlanoAcao com UUID do risco no campo `risco`; rejeicao de UUID invalido
- `TestMonitoramentoSerializerUUID`: criacao de Monitoramento com UUID do risco no campo `risco`; rejeicao de UUID invalido

#### `backend/tests/unit/riscos/test_exporters.py`

- comportamento dos helpers internos de exportacao
- exportacao da lista em Excel
- exportacao do plano individual em Excel
- exportacao do plano individual em PDF

## Testes de componente

Nesta documentacao, estamos tratando como **testes de componente** aqueles que validam um modulo funcional do sistema em uma camada especifica, normalmente um endpoint, view ou comando.

### Arquivos classificados como testes de componente

- `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`
- `backend/tests/component/usuarios/test_normalizar_setores_legados.py`
- `backend/tests/component/usuarios/test_views.py`
- `backend/tests/component/riscos/test_views.py`

### O que esta coberto como teste de componente

#### `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`

- execucao do comando `importar_unidades_ufsm`
- importacao de unidades oficiais com os metadados da UFSM
- geracao correta de labels curto e completo
- idempotencia da importacao
- desativacao opcional de setores legados

#### `backend/tests/component/usuarios/test_normalizar_setores_legados.py`

- localizacao da unidade oficial equivalente para um setor legado
- remapeamento de vinculos antigos de usuario para unidade oficial
- remapeamento de riscos antigos para unidades oficiais equivalentes

#### `backend/tests/component/usuarios/test_views.py`

- login
- registro de novo usuario (restrito a superusuario)
- leitura de perfil autenticado
- atualizacao de perfil
- envio, validacao e redefinicao de senha
- listagem publica de setores
- listagem administrativa de unidades da UFSM exclusiva para superusuario
- listagem de membros por setor
- adicao e remocao de membros da equipe (restrito a gestor_adm)
- bloqueio de registro para nao autenticado e gestor comum
- listagem administrativa de usuarios (superusuario)
- soft delete e reativacao de usuario pelo admin
- bloqueio de desativacao de superusuario

#### `backend/tests/component/riscos/test_views.py`

- leitura de riscos por gestores de setores diferentes
- bloqueio de edicao indevida
- bloqueio de criacao em setor nao vinculado
- verificacao da permissao `PertenceAoSetorDoRisco`
- paginacao da listagem de planos
- filtros por setor
- busca textual expandida (evento, causa, consequencia, macroprocesso, objetivo, responsavel)
- ordenacao estavel de objetivos e macroprocessos
- ordenacao por nivel de risco e prazo
- exportacao para Excel
- exportacao para PDF
- dados consolidados da dashboard com filtros por setor e periodo
- dados analiticos da dashboard e do mapa de riscos
- soft delete: DELETE retorna 204 e mantém registro com ativo=False
- soft delete: risco desativado retorna 404 para gestores
- superusuario ve riscos desativados com `?incluir_inativos=true`
- `TestRiscoSerializerCamposComputados`: campos `nivel_risco` e `nivel_residual` calculados e expostos no serializer
- `TestPlanoAcaoAutoProgresso`: campo `progresso` vira 100 ao concluir a acao
- `TestDuplicarRisco`: endpoint `POST /{uuid}/duplicar/` cria copia do risco com planos de acao; retorna UUID distinto do original
- `TestHistoricoPlano`: endpoint `GET /{uuid}/historico/` retorna entradas em ordem decrescente; registra historico na criacao e edicao do plano
- `TestMonitoramentoViewSet`: criacao e listagem de monitoramentos com filtro por UUID do risco; campo `risco` aceita UUID
- `TestPlanoAcaoFiltroUUID`: filtro `?risco=<uuid>` retorna apenas acoes do risco informado; UUID invalido retorna lista vazia
- `TestBuscaExpandidaEOrdenacao`: busca por macroprocesso, objetivo e responsavel; ordenacao por `nivel_asc`, `nivel_desc`, `prazo_asc` e `prazo_desc`
- `TestExportarRelatorioGerencial`: endpoint `GET /exportar-relatorio/` retorna PDF com Content-Type correto

## Testes de integracao

Os testes de integracao verificam a comunicacao entre mais de uma camada do sistema, por exemplo:

- requisicao HTTP -> view -> serializer -> model -> banco
- comando de management -> model -> banco
- regra de negocio + autenticacao + permissao + persistencia

### Arquivos atuais de integracao

Hoje a pasta de integracao ja possui arquivos reais:

- `backend/tests/integration/test_dashboard_fluxo_risco.py`
- `backend/tests/integration/test_mapa_fluxo_risco.py`
- `backend/tests/integration/test_exportacoes_fluxo.py`
- `backend/tests/integration/test_gerencial_fluxo.py`
- `backend/tests/integration/test_recuperacao_senha_fluxo.py`

### O que estes testes cobrem

- criacao de risco e reflexo na dashboard
- criacao de risco e reflexo no mapa de riscos
- exportacao de plano individual em PDF e Excel
- fluxo completo de recuperacao de senha

### Relacao com os testes de componente

Mesmo com a nova pasta de integracao, parte dos testes de componente ainda cobre integracao de fato, especialmente:

- `backend/tests/component/usuarios/test_views.py`
- `backend/tests/component/usuarios/test_importar_unidades_ufsm.py`
- `backend/tests/component/usuarios/test_normalizar_setores_legados.py`
- `backend/tests/component/riscos/test_views.py`

## Como executar os testes

Com o ambiente virtual ativo e as dependencias instaladas, a partir de `backend/`:

```bash
cd backend
python -m pytest
```

Para cobertura:

```bash
python -m pytest --cov=. --cov-report=term-missing
```

Como a suite agora esta centralizada em `backend/tests/`, o `pytest` usa essa pasta como ponto principal de descoberta.

Para os testes do frontend, a partir de `frontend/`:

```bash
npm run test:run
```

## Automacao no GitHub Actions

Os testes tambem sao executados pela workflow:

```text
.github/workflows/ci.yml
```

Essa automacao:

- executa em `push`
- executa em `pull_request`
- sobe um PostgreSQL para testes
- instala dependencias
- aplica migrations
- executa `pytest`
- executa lint, testes e build do frontend

## Observacoes finais

- os testes de frontend ficam em `frontend/src/`, ao lado dos arquivos testados (`*.test.js` e `*.test.jsx`)
- a estrutura fisica agora possui testes reais em `backend/tests/integration/` e esta pronta para crescer por fluxo
