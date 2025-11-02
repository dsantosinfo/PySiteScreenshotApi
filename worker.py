import logging
from redis import Redis
from rq import SimpleWorker
from app.core.config import settings

# Configura o logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == '__main__':
    logger.info("Iniciando RQ Worker...")
    
    # Conecta ao Redis usando a configuração central
    redis_conn = Redis.from_url(settings.REDIS_URL)
    
    # Ouve a fila 'default'
    worker = SimpleWorker(['default'], connection=redis_conn)
    
    logger.info("Worker pronto para processar tarefas da fila 'default'.")
    
    # --- ALTERAÇÃO AQUI ---
    # Desabilita o agendador (que causa o erro SIGALRM) e mantém o burst mode para Windows
    worker.work()