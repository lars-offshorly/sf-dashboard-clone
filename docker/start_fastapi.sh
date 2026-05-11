#!/bin/bash
echo "start alembic for  migrations"
alembic upgrade head

echo "start fastapi"
#gunicorn knit_orchestration.wsgi:application --workers 2 --bind=0.0.0.0:8000
gunicorn -w 2 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
