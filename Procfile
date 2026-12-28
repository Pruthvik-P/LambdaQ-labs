api: uvicorn src.app:app --reload
worker: celery -A src.celery_app:celery worker --pool=threads --concurrency=4 --loglevel=info
beat: celery -A src.celery_app:celery beat --loglevel=info