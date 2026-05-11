import json
import sys
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Union, Any
from uuid import uuid4

import boto3  # type: ignore

from core.conf import settings, current_tenant_schema
from core.models.commons.database import get_session
from core.util.tenant_utils import get_cached_organization

logger = settings.LOGGER


def requires_patch(
    old_dict: dict, new_dict: dict, exclude_fields=("updated_by",)
) -> bool:
    for key, value in new_dict.items():  # pylint:disable=consider-using-any-or-all
        if (
            key not in exclude_fields
            and value is not None
            and key in old_dict
            and old_dict[key] != value
        ):
            return True
    return False


def get_uuid():
    return str(uuid4())


def json_serial(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    # serialize decimal
    if isinstance(obj, Decimal):
        return float(obj)
    try:
        return str(obj)
    except TypeError:
        raise TypeError(f"Type {type(obj)} not serializable")


def publish_to_sns_topic(messages: list) -> None:
    if not settings.IS_SNS_MESSAGING_ENABLED or "test" in sys.argv:
        return

    with get_session() as session:
        organization = get_cached_organization(
            session, schema_name=current_tenant_schema.get()
        )
    for message in messages:
        message["organizationId"] = organization.id

    try:
        sns_client = boto3.client(
            "sns",
            settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
        message_batches = [messages[i : i + 10] for i in range(0, len(messages), 10)]
        for batch_index, message_batch in enumerate(message_batches):
            response = sns_client.publish_batch(
                TopicArn=settings.SNS_TOPIC_ARN,
                PublishBatchRequestEntries=[
                    {
                        "Id": f"{batch_index}_{index}",
                        "Message": json.dumps(message, default=json_serial),
                    }
                    for index, message in enumerate(message_batch)
                ],
            )
            logger.info("SNS response for batch %d: %s", batch_index, response)
    except Exception as e:  # pylint: disable=broad-except
        logger.warning("SNS error: %s", e)


def int_or_float(v: Any) -> Optional[Union[int, float]]:
    if isinstance(v, str):
        if v.isnumeric():
            return int(v)
        try:
            return float(v)
        except ValueError:
            return None
    elif isinstance(v, (int, float)):
        return v
    return None
