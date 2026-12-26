# Instalação

Esta página descreve a instalação do projeto em **Windows 11** e em sistemas **Unix**, como **Ubuntu**.

## Pré-requisitos

Antes de executar o projeto, tenha instalado:

- Python 3.11 ou 3.12;
- Node.js 22.13+ ou 24+;
- Docker com suporte a Compose;
- Git.

## 1. Clonar o repositório

```bash
git clone https://github.com/matheuskotayko/gestao-riscos-ufsm.git
cd gestao-riscos-ufsm
```

## 2. Criar o ambiente virtual

```bash
python -m venv .venv
```

## 3. Ativar o ambiente virtual

No **Windows 11**:

```powershell
.\.venv\Scripts\Activate.ps1
```

No **Ubuntu/Linux**:

```bash
source .venv/bin/activate
```

## 4. Instalar dependências do backend

```bash
pip install -r backend/requirements-dev.txt
```

O arquivo `requirements-dev.txt` já inclui todas as dependências de produção (`requirements.txt`) e as ferramentas de desenvolvimento: pytest, pylint, ruff e mkdocs.

## 5. Variáveis de ambiente

Crie um arquivo `.env` a partir do modelo.

No **Windows 11**:

```powershell
Copy-Item .env.example .env
```

No **Ubuntu/Linux**:

```bash
cp .env.example .env
```

Use os valores locais abaixo:

```env
DATABASE_NAME=gestao_risco_ufsm
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_HOST=localhost
DATABASE_PORT=5433
SECRET_KEY=django-insecure-development-only-key
DEBUG=True
```

## 6. Banco de dados

Suba o PostgreSQL com Docker Compose:

```bash
docker compose up -d db
```

Depois, aplique as migrations (a partir de `backend/`):

```bash
cd backend
python manage.py migrate
```

## 7. Popular dados de apresentação (opcional)

Para limpar o banco e inserir dados realistas prontos para demonstração. O comando **apaga todos os usuários e riscos** e só roda com `DEBUG=True` ou `SEED_DEMO=true`:

```bash
python manage.py seed_apresentacao
```

Isso cria 1 administrador, 18 gestores (2 por setor) e 9 planos de risco cobrindo todas as categorias e níveis de risco.

Acesso do administrador:

```text
SIAPE: 9108567
```

Senha padrão para todos os usuários (administrador e gestores):

```text
12345678
```

## 8. Frontend

Instale as dependências do frontend:

```bash
cd frontend
npm ci
cd ..
```

## 9. Execução local

Inicie o backend (a partir de `backend/`):

```bash
cd backend
python manage.py runserver
```

Inicie o frontend em outro terminal:

```bash
cd frontend
npm run dev
```

## 10. Validação

Execute os testes automatizados (a partir de `backend/`):

```bash
cd backend
python -m pytest
python -m ruff check .
```

Valide o frontend (a partir de `frontend/`):

```bash
cd frontend
npm run lint
npm run test:run
npm run build
```

Valide a documentação (a partir da raiz):

```bash
python -m mkdocs build
```
