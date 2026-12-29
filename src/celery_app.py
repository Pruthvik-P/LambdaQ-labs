from celery import Celery
import celery

from src.config import REDIS_URL

celery = Celery("jobs", broker= REDIS_URL, include=["src.task"])

celery.conf.update(
  task_acks_late =True,
  task_reject_on_worker_lost=True,
  worker_prefetch_multiplier=1,
  beat_schedule={"sweep": {"task": "sweep", "schedule":2.0}}
)