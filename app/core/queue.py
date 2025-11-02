from redis import Redis
from rq import Queue
from app.core.config import settings

# Conexão centralizada com o Redis
redis_conn = Redis.from_url(settings.REDIS_URL)

# Fila principal de tarefas (nome 'default')
task_queue = Queue(connection=redis_conn)

# Define o tempo de vida (TTL) para chaves de tarefas no Redis (1 hora)
TASK_TTL_SECONDS = 3600