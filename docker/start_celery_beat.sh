#!/bin/bash
echo "start celery beat"
poetry run celery -A celery_app beat -l INFO --scheduler core.util.tenant_scheduler:TenantAwareScheduler
