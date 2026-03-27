# Assistente de Triagem e Conferência Documental para Tabelionato

MVP de plataforma web para triagem assistida de documentos em tabelionatos.
O sistema **não toma decisão jurídica**. Toda análise é apresentada como sugestão, alerta ou pendência para revisão humana obrigatória.

---

## Funcionalidades do MVP

- Cadastro de processos com protocolo automático (`TAB-YYYYMMDD-XXXXX`)
- Upload de múltiplos documentos (PDF, PNG, JPG)
- Classificação automática por heurística (RG, CPF, CNH, Certidão, Comprovante de Endereço, Procuração)
- Extração de campos via regex (nome, CPF, RG, data de nascimento, estado civil, endereço)
- Motor de regras para o ato **Procuração** com 9 regras de validação
- Geração de pendências, alertas e inconsistências por severidade
- Revisão manual obrigatória com registro de auditor
- Auditoria completa de eventos com timeline

---

## Arquitetura

```
backend/   FastAPI + SQLAlchemy 2.0 + PostgreSQL
frontend/  Next.js 14 + TypeScript + Tailwind CSS
```

---

## Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) e [Docker Compose](https://docs.docker.com/compose/install/) instalados
- Portas `3000`, `8000` e `5432` disponíveis

---

## Subindo o projeto

### 1. Clonar e configurar

```bash
git clone <repo-url>
cd leituraDocumentos
cp .env.example .env
```

### 2. Subir com Docker Compose

```bash
docker compose up --build
```

Aguarde os três containers iniciarem:
- `tabelionato_db` — PostgreSQL (porta 5432)
- `tabelionato_backend` — FastAPI (porta 8000)
- `tabelionato_frontend` — Next.js (porta 3000)

As tabelas do banco são criadas automaticamente no startup do backend.

### 3. Acessar

| Serviço | URL |
|---|---|
| Interface Web | http://localhost:3000 |
| API REST | http://localhost:8000 |
| Documentação API (Swagger) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

---

## Carregando dados de exemplo

Com os containers rodando:

```bash
docker exec tabelionato_backend python seeds/seed_data.py
```

Isso cria 3 processos com documentos, campos extraídos, resultados de regras e logs de auditoria para demonstração.

---

## Desenvolvimento local (sem Docker)

### Backend

```bash
cd backend

# Criar ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou .venv\Scripts\activate no Windows

pip install -r requirements.txt

# Configurar banco local no .env
echo "DATABASE_URL=postgresql://postgres:postgres@localhost:5432/tabelionato" > .env

uvicorn app.main:app --reload --port 8000
```

> Para OCR funcional em imagens, instale `tesseract-ocr` e `tesseract-ocr-por` no sistema operacional.
> Sem Tesseract, documentos de imagem são marcados como `baixa_legibilidade` (comportamento esperado no MVP).

### Frontend

```bash
cd frontend
npm install

# Criar .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local

npm run dev
```

---

## Estrutura de pastas

```
leituraDocumentos/
├── backend/
│   ├── app/
│   │   ├── main.py              # Entrypoint FastAPI
│   │   ├── config.py            # Configurações (pydantic-settings)
│   │   ├── database.py          # Engine + sessão SQLAlchemy
│   │   ├── models/              # Modelos ORM (SQLAlchemy 2.0)
│   │   ├── schemas/             # Schemas Pydantic (request/response)
│   │   ├── repositories/        # Acesso a dados (CRUD)
│   │   ├── services/            # Lógica de negócio
│   │   │   ├── classification_service.py  # Classificação heurística
│   │   │   ├── extraction_service.py      # Extração regex + OCR
│   │   │   ├── analysis_service.py        # Orquestração da análise
│   │   │   ├── process_service.py
│   │   │   └── document_service.py
│   │   ├── rules/               # Motor de regras
│   │   │   ├── base_rule.py     # ABC BaseRule + RuleViolation
│   │   │   ├── engine.py        # RulesEngine
│   │   │   └── procuracao/      # 9 regras para o ato Procuração
│   │   ├── audit/               # Serviço de auditoria
│   │   └── routes/              # Rotas REST
│   ├── seeds/seed_data.py       # Dados de exemplo
│   ├── uploads/                 # Arquivos enviados (volume Docker)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                 # App Router Next.js
│   │   │   ├── page.tsx         # Dashboard
│   │   │   └── processos/
│   │   │       ├── novo/        # Criar processo
│   │   │       └── [id]/        # Detalhe do processo
│   │   ├── components/          # Componentes React
│   │   │   └── ui/              # Componentes base (Badge, Button, Card)
│   │   ├── lib/api.ts           # Cliente Axios
│   │   └── types/index.ts       # Tipos TypeScript
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## API REST — Principais Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/v1/processos` | Listar processos |
| POST | `/api/v1/processos` | Criar processo |
| GET | `/api/v1/processos/{id}` | Detalhe do processo |
| PUT | `/api/v1/processos/{id}` | Atualizar processo |
| DELETE | `/api/v1/processos/{id}` | Excluir processo |
| POST | `/api/v1/processos/{id}/revisao` | Registrar revisão manual |
| GET | `/api/v1/processos/{id}/documentos` | Listar documentos |
| POST | `/api/v1/processos/{id}/documentos` | Upload de documento |
| DELETE | `/api/v1/documentos/{doc_id}` | Excluir documento |
| POST | `/api/v1/processos/{id}/analisar` | Executar análise |
| GET | `/api/v1/processos/{id}/resultado` | Último resultado de análise |
| GET | `/api/v1/processos/{id}/auditoria` | Log de auditoria |
| GET | `/health` | Health check |

---

## Status de Processo

| Status | Descrição |
|--------|-----------|
| `rascunho` | Processo criado, sem documentos processados |
| `em_analise` | Análise em execução |
| `revisao_necessaria` | Regras críticas disparadas |
| `pronto_conferencia` | Pronto para revisão humana |
| `concluido` | Revisão manual concluída |

---

## Motor de Regras — Procuração

| Regra | Severidade | Categoria |
|-------|-----------|-----------|
| Documento de identificação ausente | Crítico | Identificação |
| Baixa legibilidade | Alerta | Legibilidade |
| CPF não encontrado | Crítico | CPF |
| Formato de CPF inválido | Alerta | CPF |
| CPF divergente entre documentos | Crítico | Inconsistência |
| Nome ausente | Pendência | Completude |
| Nome divergente entre documentos | Alerta | Inconsistência |
| Comprovante de endereço ausente | Pendência | Completude |
| Documento sem texto extraído | Alerta | Legibilidade |

---

## Notas do MVP

- **Extração de texto**: realizada via regex sobre texto extraído do PDF (PyPDF2) ou OCR (Tesseract). Para documentos de imagem sem Tesseract instalado, o sistema marca `baixa_legibilidade` e continua funcionando.
- **Classificação**: heurística por palavras-chave no nome do arquivo e no texto extraído. Preparada para futura integração com LLM.
- **OCR/LLM**: a arquitetura está preparada para substituir o `extraction_service` e `classification_service` por chamadas a serviços externos (AWS Textract, Google Document AI, OpenAI) sem alterar o restante do sistema.
- **Decisão jurídica**: o sistema nunca apresenta resultados como "válido juridicamente". Todo output usa terminologia de sugestão, alerta e pendência.

---

## Comandos úteis

```bash
# Ver logs do backend
docker logs tabelionato_backend -f

# Acessar banco de dados
docker exec -it tabelionato_db psql -U postgres -d tabelionato

# Parar tudo
docker compose down

# Parar e remover volumes (apaga dados)
docker compose down -v

# Rebuild após mudanças no código
docker compose up --build
```
