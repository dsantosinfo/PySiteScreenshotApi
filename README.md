# 📸 PySiteScreenshot API

> API robusta e assíncrona para captura de screenshots de páginas web, construída com FastAPI, RQ (Redis Queue) e Playwright.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ Características

- **⚡ Processamento Assíncrono**: Utiliza RQ (Redis Queue) para processar capturas em background sem bloquear a API
- **🎭 Renderização Completa**: Powered by Playwright (Chromium) com suporte completo a JavaScript
- **🔐 Segurança**: Autenticação via API Key (Bearer Token)
- **💾 Armazenamento Eficiente**: Imagens armazenadas diretamente no Redis (sem filesystem)
- **♻️ Auto-limpeza**: Expiração automática de tarefas após 1 hora (configurável)
- **✅ Validação Rigorosa**: Validação de entrada com Pydantic (HttpUrl, tipos seguros)
- **📚 Documentação Automática**: OpenAPI/Swagger UI (`/docs`) e ReDoc (`/redoc`)
- **🐳 Docker Ready**: Configuração completa com Docker Compose

## 🏗️ Arquitetura

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Cliente   │─────▶│  FastAPI API │─────▶│    Redis    │
│             │◀─────│  (Uvicorn)   │◀─────│   (Queue)   │
└─────────────┘      └──────────────┘      └─────────────┘
                            │                      ▲
                            │                      │
                            ▼                      │
                     ┌──────────────┐             │
                     │  RQ Worker   │─────────────┘
                     │ (Playwright) │
                     └──────────────┘
```

## 📋 Pré-requisitos

### Desenvolvimento Local
- Python 3.10 ou superior
- Redis 6.0+
- Git

### Produção (Docker)
- Docker 20.10+
- Docker Compose 1.29+

## 🚀 Instalação e Configuração

### Opção 1: Docker Compose (Recomendado)

1. **Clone o repositório**
```bash
git clone https://github.com/seu-usuario/PySiteScreenshotApi.git
cd PySiteScreenshotApi
```

2. **Configure as variáveis de ambiente**
```bash
cp .env.example .env
```

Edite o arquivo `.env`:
```env
REDIS_URL="redis://redis:6379/0"
API_KEY="sua-chave-secreta-super-forte-aqui"
```

> 💡 **Dica**: Gere uma API Key segura com: `openssl rand -hex 32`

3. **Inicie os serviços**
```bash
docker-compose up -d
```

4. **Verifique se está funcionando**
```bash
curl http://localhost:8000/health
```

### Opção 2: Ambiente Local

1. **Clone e configure o ambiente virtual**
```bash
git clone https://github.com/seu-usuario/PySiteScreenshotApi.git
cd PySiteScreenshotApi
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

2. **Instale as dependências**
```bash
pip install -r requirements.txt
playwright install chromium
```

3. **Configure as variáveis de ambiente**
```bash
cp .env.example .env
# Edite o .env com suas configurações
```

4. **Inicie o Redis** (em terminal separado)
```bash
redis-server
```

5. **Inicie a API** (terminal 1)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

6. **Inicie o Worker** (terminal 2)
```bash
python worker.py
```

## 📖 Documentação da API

### Endpoints Disponíveis

#### 🔍 Health Check
```http
GET /health
```
Verifica se a API está respondendo.

#### 📤 Submeter Captura
```http
POST /api/v1/screenshots/submit
Authorization: Bearer {API_KEY}
Content-Type: application/json

{
  "url": "https://example.com",
  "full_page": true,
  "wait_for_lazy": true
}
```

**Parâmetros:**
- `url` (obrigatório): URL da página a ser capturada
- `full_page` (opcional, padrão: `true`): Capturar página completa com scroll
- `wait_for_lazy` (opcional, padrão: `true`): Aguardar carregamento de imagens lazy

**Resposta (202 Accepted):**
```json
{
  "data": {
    "task_id": "a1b2c3d4-e5f6-7890-a1b2-c3d4e5f67890",
    "status": "pending"
  },
  "links": [
    {
      "rel": "status",
      "href": "http://localhost:8000/api/v1/screenshots/status/{task_id}",
      "method": "GET"
    },
    {
      "rel": "download",
      "href": "http://localhost:8000/api/v1/screenshots/download/{task_id}",
      "method": "GET"
    }
  ]
}
```

#### 📊 Verificar Status
```http
GET /api/v1/screenshots/status/{task_id}
Authorization: Bearer {API_KEY}
```

**Status possíveis:**
- `pending`: Tarefa aguardando processamento
- `completed`: Captura concluída com sucesso
- `failed`: Erro durante a captura

#### 💾 Baixar Screenshot
```http
GET /api/v1/screenshots/download/{task_id}
Authorization: Bearer {API_KEY}
```

Retorna a imagem PNG se a tarefa estiver concluída.

### Exemplos Práticos

#### cURL

```bash
# 1. Submeter tarefa
curl -X POST http://localhost:8000/api/v1/screenshots/submit \
  -H "Authorization: Bearer sua-api-key-aqui" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://github.com",
    "full_page": true,
    "wait_for_lazy": true
  }'

# 2. Verificar status
curl -X GET http://localhost:8000/api/v1/screenshots/status/{task_id} \
  -H "Authorization: Bearer sua-api-key-aqui"

# 3. Baixar imagem
curl -X GET http://localhost:8000/api/v1/screenshots/download/{task_id} \
  -H "Authorization: Bearer sua-api-key-aqui" \
  --output screenshot.png
```

#### Python

```python
import requests
import time

BASE_URL = "http://localhost:8000"
API_KEY = "sua-api-key-aqui"
headers = {"Authorization": f"Bearer {API_KEY}"}

# Submeter tarefa
response = requests.post(
    f"{BASE_URL}/api/v1/screenshots/submit",
    headers=headers,
    json={
        "url": "https://github.com",
        "full_page": True,
        "wait_for_lazy": True
    }
)
task_id = response.json()["data"]["task_id"]
print(f"Task ID: {task_id}")

# Aguardar conclusão
while True:
    status_response = requests.get(
        f"{BASE_URL}/api/v1/screenshots/status/{task_id}",
        headers=headers
    )
    status = status_response.json()["data"]["status"]
    print(f"Status: {status}")
    
    if status == "completed":
        break
    elif status == "failed":
        print("Erro na captura!")
        exit(1)
    
    time.sleep(2)

# Baixar imagem
img_response = requests.get(
    f"{BASE_URL}/api/v1/screenshots/download/{task_id}",
    headers=headers
)

with open("screenshot.png", "wb") as f:
    f.write(img_response.content)

print("Screenshot salvo com sucesso!")
```

## 🔧 Configuração

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `REDIS_URL` | URL de conexão do Redis | `redis://127.0.0.1:6379/0` |
| `API_KEY` | Chave de autenticação da API | - (obrigatório) |

### Configurações Avançadas

Edite `app/core/queue.py` para ajustar:

```python
# TTL das tarefas no Redis (em segundos)
TASK_TTL_SECONDS = 3600  # 1 hora
```

Edite `app/tasks.py` para ajustar timeouts do Playwright:

```python
# Timeout de navegação (ms)
page.goto(url, wait_until='networkidle', timeout=30000)

# Timeout de captura (ms)
screenshot_bytes = page.screenshot(timeout=15000)
```

## 📁 Estrutura do Projeto

```
PySiteScreenshotApi/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints.py    # Rotas da API
│   │       └── models.py       # Modelos Pydantic
│   ├── core/
│   │   ├── config.py          # Configurações
│   │   ├── queue.py           # Conexão Redis/RQ
│   │   └── security.py        # Autenticação
│   ├── main.py                # Aplicação FastAPI
│   └── tasks.py               # Tarefas do Worker
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── worker.py                  # Script do Worker RQ
├── .env.example
└── README.md
```

## 🐳 Docker

### Comandos Úteis

```bash
# Iniciar serviços
docker-compose up -d

# Ver logs
docker-compose logs -f

# Ver logs apenas da API
docker-compose logs -f api

# Ver logs apenas do Worker
docker-compose logs -f worker

# Parar serviços
docker-compose down

# Parar e remover volumes
docker-compose down -v

# Rebuild após mudanças
docker-compose up -d --build
```

### Escalando Workers

```bash
# Iniciar múltiplos workers
docker-compose up -d --scale worker=3
```

## 🧪 Testes

Acesse a documentação interativa em:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔒 Segurança

- ✅ Autenticação via Bearer Token (API Key)
- ✅ Validação rigorosa de URLs
- ✅ Sandbox do Playwright (flags `--no-sandbox`)
- ✅ Timeout de requisições HTTP
- ✅ Expiração automática de dados sensíveis

### Boas Práticas

1. **Nunca comite a API Key** no controle de versão
2. **Use HTTPS** em produção
3. **Configure um reverse proxy** (Nginx/Traefik) com rate limiting
4. **Monitore o uso do Redis** para evitar sobrecarga
5. **Implemente logs estruturados** para auditoria

## 🚨 Troubleshooting

### Erro: "Task not found or expired"
- A tarefa expirou (> 1 hora). Submeta novamente.

### Erro: "Connection refused" no Redis
- Verifique se o Redis está rodando: `redis-cli ping`
- Confirme a `REDIS_URL` no `.env`

### Worker não processa tarefas
- Verifique os logs: `docker-compose logs worker`
- Confirme que o worker está conectado ao Redis correto
- Reinicie o worker: `docker-compose restart worker`

### Screenshots vazios ou incompletos
- Aumente o `wait_for_lazy` timeout em `tasks.py`
- Adicione `page.wait_for_timeout()` adicional
- Verifique se a URL é acessível publicamente

## 📊 Performance

### Benchmarks (exemplo)

- **Submissão**: ~10ms
- **Captura simples**: 2-5s
- **Captura full-page**: 5-15s
- **Throughput**: ~50-100 screenshots/min (1 worker)

### Otimizações

- Use múltiplos workers para processamento paralelo
- Configure Redis com persistência adequada (RDB/AOF)
- Implemente cache de screenshots frequentes
- Use CDN para servir imagens

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 🙏 Agradecimentos

- [FastAPI](https://fastapi.tiangolo.com/) - Framework web moderno
- [Playwright](https://playwright.dev/) - Automação de navegadores
- [RQ](https://python-rq.org/) - Fila de tarefas Redis
- [Redis](https://redis.io/) - Armazenamento in-memory

---

<div align="center">

**Desenvolvido com ❤️ por [DSantos Info](https://dsantosinfo.com.br)**

⭐ Se este projeto foi útil, considere dar uma estrela!

[Reportar Bug](https://github.com/seu-usuario/PySiteScreenshotApi/issues) · [Solicitar Feature](https://github.com/seu-usuario/PySiteScreenshotApi/issues)

</div>