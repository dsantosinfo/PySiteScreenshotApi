from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Carrega e valida as configurações a partir de variáveis de ambiente.
    """
    REDIS_URL: str
    API_KEY: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8')

# Instância única das configurações
settings = Settings()