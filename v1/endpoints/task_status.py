from fastapi import APIRouter
from fastapi.responses import JSONResponse
from starlette import status
from celery_app import app as current_celery_app

router = APIRouter(tags=["task_status"])


@router.get("/tasks/{task_id}/status/")
def get_task_status(task_id: str) -> JSONResponse:
    task_result = current_celery_app.AsyncResult(task_id)

    if not task_result.ready():
        return JSONResponse(
            {"message": "Task is in pending status"},
            status_code=status.HTTP_204_NO_CONTENT,
        )

    if task_result.successful():
        return JSONResponse({"message": "OK"})

    return JSONResponse(
        {"message": str(task_result.traceback)},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
