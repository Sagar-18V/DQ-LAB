from celery import Celery

from app.core.config import settings

celery_app = Celery("dq", broker=settings.REDIS_URL, include=["app.worker.tasks"])
