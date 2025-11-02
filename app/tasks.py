import logging
from playwright.sync_api import sync_playwright
from app.core.queue import redis_conn, TASK_TTL_SECONDS

# Configuração de logging para o worker
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def capture_screenshot(task_id: str, url: str, full_page: bool, wait_for_lazy: bool):
    """
    Tarefa do worker (executada pelo RQ) para capturar o screenshot.
    Salva os bytes da imagem diretamente no Redis.
    """
    task_key = f"task:{task_id}"
    logger.info(f"Processando task {task_id} para URL: {url}")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-setuid-sandbox"]
            )
            page = browser.new_page()
            # Definir um user-agent real pode ajudar a evitar bloqueios
            page.set_extra_http_headers({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"})
            
            page.goto(url, wait_until='networkidle', timeout=30000)
            
            if wait_for_lazy:
                # Simula a rolagem para carregar imagens/conteúdo lazy
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(3000) # Aguarda o conteúdo carregar
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(1000)
            
            screenshot_bytes = page.screenshot(
                full_page=full_page,
                type='png',
                timeout=15000
            )
            
            browser.close()
            
            # Sucesso: Salva os bytes da imagem e o status no Redis
            redis_conn.hset(task_key, mapping={
                "status": "completed",
                "image_data": screenshot_bytes,
                "url": url
            })
            logger.info(f"Task {task_id} concluída com sucesso.")
            
    except Exception as e:
        # Falha: Salva o status e a mensagem de erro no Redis
        error_message = f"Failed to capture screenshot: {type(e).__name__}: {str(e)}"
        logger.error(f"Task {task_id} falhou. Erro: {error_message}")
        redis_conn.hset(task_key, mapping={
            "status": "failed",
            "error": error_message,
            "url": url
        })
    finally:
        # Garante que a chave expire após o processamento (sucesso ou falha)
        redis_conn.expire(task_key, TASK_TTL_SECONDS)