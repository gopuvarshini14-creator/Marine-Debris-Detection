"""
Optional Celery worker for offloading video processing to a separate process
(recommended for production so long videos don't block API workers).

Enable with USE_CELERY=true, run Redis, then start a worker:
    celery -A app.celery_app worker --loglevel=info

The API (app/api/detect.py) currently uses FastAPI BackgroundTasks by default
so the project runs with zero extra infrastructure out of the box. Swapping
to Celery only requires calling `process_video_task.delay(...)` instead of
`background_tasks.add_task(...)` in detect.py - the pipeline logic is identical.
"""
from celery import Celery
from app.config import settings

celery_app = Celery("marineguard", broker=settings.REDIS_URL, backend=settings.REDIS_URL)


@celery_app.task(name="process_video_task")
def process_video_task(video_id: int):
    from app.api.detect import _run_pipeline
    _run_pipeline(video_id)
