# Instruções para Rodar o Projeto (Gestão de Risco UFSM)

Este guia resume a execução do projeto em **Windows 11** e em sistemas **Unix**, como **Ubuntu**, sem Docker (backend e frontend rodando localmente). Para o caminho recomendado com Docker Compose, veja o [README](README.md).

O código Python fica em `backend/` e o React em `frontend/`.

## 1. Pré-requisitos

- Python 3.11 ou 3.12;
- Node.js 18 ou superior;
- Docker com suporte a Compose;
- Git.

## 2. Configuração inicial

Crie o ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual.

No **Windows 11**:

```powershell
.\.venv\Scripts\Activate.ps1
```

No **Ubuntu/Linux**:

```bash
source .venv/bin/activate
```

Instale as dependências do backend:

```bash
pip install -r backend/requirements.txt
pip install "psycopg[binary]"
```

## 3. Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto, a partir do modelo.

No **Windows 11**:

```powershell
Copy-Item .env.example .env
```

No **Ubuntu/Linux**:

```bash
cp .env.example .env
```

## 4. Banco de dados

Com o Docker em execução, suba o PostgreSQL:

```bash
docker compose up -d db
```

Depois, aplique as migrations:

```bash
cd backend
python manage.py migrate
```

## 5. Popular dados de apresentação (opcional)

Para limpar o banco e inserir dados realistas prontos para demonstração:

```bash
python manage.py seed_apresentacao
```

Limpa o banco e cria 1 administrador, 18 gestores (2 por setor, sendo 1 `gestor_adm` e 1 `gestor`) e 9 planos de risco cobrindo todas as categorias e níveis de risco.

Senha padrão para todos os usuários (administrador e gestores):

```text
12345678
```

Acesso do administrador:

```text
SIAPE: 9108567
```

## 6. Rodar o backend

Ainda dentro de `backend/`:

```bash
python manage.py runserver
```

O backend ficará disponível em `http://localhost:8000/`.

## 7. Frontend

Em outro terminal, a partir da raiz do projeto:

```bash
cd frontend
npm install
npm run dev
```

O frontend ficará disponível em `http://localhost:5173/`.

## 8. Endpoints principais

### Usuários

- **Login**: `POST /api/usuarios/login/`
- **Registro**: `POST /api/usuarios/registro/`
- **Unidades/Departamentos**: `GET /api/usuarios/setores/`  
  A rota continua com o nome `setores` por compatibilidade, mas retorna as unidades reais da UFSM.
- **Atualizar perfil**: `PATCH /api/usuarios/me/`
- **Recuperação de senha**: `POST /api/usuarios/recuperar-senha/enviar/`, `validar/` e `redefinir/`

### Gestão de riscos

- **Desafios, objetivos e macroprocessos**: `/api/riscos/desafios/`, `/api/riscos/objetivos/`, `/api/riscos/macroprocessos/`
- **Planos de risco**: `/api/riscos/planos/` — rotas de detalhe usam `{uuid}` (ex: `/api/riscos/planos/{uuid}/`)
- **Duplicar plano**: `POST /api/riscos/planos/{uuid}/duplicar/`
- **Histórico de alterações**: `GET /api/riscos/planos/{uuid}/historico/`
- **Relatório gerencial**: `GET /api/riscos/planos/exportar-relatorio/`
- **Ações de tratamento**: `/api/riscos/acoes/` — aceita filtro `?risco=<uuid>`
- **Monitoramento**: `/api/riscos/monitoramentos/` — aceita filtro `?risco=<uuid>`

## 9. Validação

A partir de `backend/`, com o ambiente virtual ativado:

```bash
cd backend
python -m pytest
python -m ruff check .
```

Para validar o linter e o build do frontend, a partir de `frontend/`:

```bash
cd frontend
npm run lint
npm run build
```

Para validar a documentação, a partir da raiz:

```bash
python -m mkdocs build
```
