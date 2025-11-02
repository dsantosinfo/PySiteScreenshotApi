from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import settings

# Esquema de autenticação Bearer (usado para a API Key)
api_key_scheme = HTTPBearer()

async def check_api_key(credentials: HTTPAuthorizationCredentials = Depends(api_key_scheme)):
    """
    Dependência de segurança para validar a API Key.
    """
    if not credentials or credentials.credentials != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key",
        )
    return credentials