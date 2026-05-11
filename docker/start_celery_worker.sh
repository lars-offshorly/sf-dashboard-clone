#!/bin/bash
echo "start celery worker"
poetry run celery -A celery_app worker -l INFO
