import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import JSONResponse
from app.core.queue import redis_conn, task_queue
from app.core.security import check_api_key
from app.api.v1 import models
from app import tasks

router = APIRouter(
    prefix="/v1/screenshots",
    tags=["Screenshots"],
    dependencies=[Depends(check_api_key)]
)

@router.post(
    "/submit",
    response_model=models.TaskSubmitResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submete uma nova tarefa de captura de tela"
)
async def submit_screenshot(
    payload: models.ScreenshotRequest,
    request: Request
):
    """
    Enfileira uma nova tarefa para captura de screenshot.
    
    A tarefa é processada em segundo plano. Use o `task_id` retornado
    para verificar o status e fazer o download.
    """
    task_id = str(uuid.uuid4())
    task_key = f"task:{task_id}"
    
    # Cria o registro inicial no Redis (status: pending)
    redis_conn.hset(task_key, mapping={
        "status": "pending",
        "url": str(payload.url)
    })
    
    # Enfileira a tarefa no RQ
    task_queue.enqueue(
        tasks.capture_screenshot,
        task_id,
        str(payload.url),
        payload.full_page,
        payload.wait_for_lazy
    )
    
    base_url = str(request.base_url)
    
    return models.TaskSubmitResponse(
        data=models.TaskSubmitData(task_id=task_id),
        links=[
            models.Link(rel="status", href=f"{base_url}api/v1/screenshots/status/{task_id}", method="GET"),
            models.Link(rel="download", href=f"{base_url}api/v1/screenshots/download/{task_id}", method="GET")
        ]
    )

@router.get(
    "/status/{task_id}",
    response_model=models.TaskStatusResponse,
    summary="Verifica o status de uma tarefa"
)
async def get_task_status(task_id: str, request: Request):
    """
    Verifica o status de uma tarefa de captura de tela (pending, completed, failed).
    """
    task_key = f"task:{task_id}"
    task_data_bytes = redis_conn.hgetall(task_key)
    
    if not task_data_bytes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or expired"
        )
    
    # Decodifica os dados do Redis
    task_data = {key.decode(): value.decode() for key, value in task_data_bytes.items() if key != b'image_data'}
    
    status_data = models.TaskStatusData(
        status=task_data.get("status", "unknown"),
        url=task_data.get("url", ""),
        error=task_data.get("error")
    )
    
    links = [
        models.Link(rel="self", href=str(request.url), method="GET")
    ]
    
    if status_data.status == "completed":
        links.append(
            models.Link(rel="download", href=f"{str(request.base_url)}api/v1/screenshots/download/{task_id}", method="GET")
        )

    return models.TaskStatusResponse(data=status_data, links=links)

@router.get(
    "/download/{task_id}",
    summary="Baixa a imagem do screenshot",
    responses={
        200: {"content": {"image/png": {}}},
        400: {"description": "Task not completed or failed"},
        404: {"description": "Task not found or expired"}
    }
)
async def download_screenshot(task_id: str):
    """
    Fornece o download direto da imagem PNG se a tarefa estiver concluída.
    """
    task_key = f"task:{task_id}"
    
    # Busca apenas os campos necessários (status e dados da imagem)
    status_bytes, image_bytes = redis_conn.hmget(task_key, ["status", "image_data"])
    
    if not status_bytes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or expired"
        )
    
    status_str = status_bytes.decode()
    
    if status_str == "failed":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Task failed and cannot be downloaded"}
        )
        
    if status_str != "completed":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Task is not yet completed"}
        )
        
    if not image_bytes:
        # Isso indica um erro interno, pois 'completed' deve ter 'image_data'
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task completed but image data is missing"
        )

    # Retorna os bytes da imagem diretamente com o MimeType correto
    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={
            "Content-Disposition": f"attachment; filename=\"screenshot_{task_id}.png\""
        }
    )