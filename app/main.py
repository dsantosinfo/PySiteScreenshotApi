from fastapi import FastAPI
from app.api.v1 import endpoints as v1_endpoints

# Configuração da Aplicação FastAPI
app = FastAPI(
    title="PySiteScreenshot API",
    description="API para capturar screenshots de páginas web usando FastAPI, RQ e Playwright.",
    version="1.0.0",
    contact={
        "name": "Seu Nome",
        "email": "seu@email.com",
    },
    openapi_tags=[
        {
            "name": "Screenshots",
            "description": "Endpoints para submeter, verificar e baixar screenshots."
        },
        {
            "name": "Health",
            "description": "Verificação de saúde da API."
        }
    ]
)

# Inclui o roteador da v1
app.include_router(v1_endpoints.router, prefix="/api")

@app.get("/health", tags=["Health"], summary="Verifica a saúde da API")
async def health_check():
    """
    Endpoint de health check. Retorna 'ok' se a API estiver no ar.
    """
    return {"status": "ok"}