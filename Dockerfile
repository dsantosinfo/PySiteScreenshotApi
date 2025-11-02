# 1. Imagem Base
# Usamos a imagem oficial do Playwright, que já inclui Python 3.11+ e
# todas as dependências de sistema e binários de navegador (chromium).
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# 2. Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# 3. Copia o arquivo de dependências
COPY requirements.txt .

# 4. Instala as dependências
# O Playwright já está na imagem, mas o pip irá verificar
# e instalar o restante (fastapi, rq, redis, etc.)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copia todo o código da aplicação
COPY . .

# 6. Expõe a porta que o Uvicorn usará
EXPOSE 8000