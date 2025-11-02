from pydantic import BaseModel, Field, HttpUrl

# --- Modelos de Request ---

class ScreenshotRequest(BaseModel):
    url: HttpUrl = Field(..., description="URL da página para capturar. Deve ser uma URL válida (http/https).")
    full_page: bool = Field(True, description="Capturar a página inteira.")
    wait_for_lazy: bool = Field(True, description="Aguardar o carregamento de conteúdo 'lazy' (rolando a página).")

# --- Modelos de Response (Seguindo diretriz de 'data', 'meta', 'links') ---

class Link(BaseModel):
    rel: str
    href: str
    method: str = "GET"

class TaskSubmitData(BaseModel):
    task_id: str
    status: str = "pending"

class TaskSubmitResponse(BaseModel):
    data: TaskSubmitData
    links: list[Link]

class TaskStatusData(BaseModel):
    status: str
    url: str
    error: str | None = Field(None, description="Detalhe do erro, se houver.")

class TaskStatusResponse(BaseModel):
    data: TaskStatusData
    links: list[Link]