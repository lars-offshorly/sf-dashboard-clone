import json

import boto3  # type: ignore

from core.conf import settings
from core.listener.events.orchestration import ORCHESTRATION_EVENTS
from core.listener.events.projects import PROJECTS_EVENTS
from core.listener.events.tickets import TICKETS_EVENTS
from core.models.commons.database import get_session
from core.util.tenant_utils import get_cached_organization

logger = settings.LOGGER

EVENTS = {
    **ORCHESTRATION_EVENTS,
    **PROJECTS_EVENTS,
    **TICKETS_EVENTS,
}


def _get_organization_for_message(db, msg):
    organization_id = msg.get("organizationId", None)
    if not organization_id:
        logger.warning(
            f"No organizationId found in message {message_raw}, defaulting to 'public'"
        )
        organization = get_cached_organization(
            db, schema_name=settings.PUBLIC_SCHEMA_NAME
        )
    else:
        organization = get_cached_organization(db, id_=organization_id)

    return organization


if __name__ == "__main__":
    sqs_client = boto3.client(
        "sqs",
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.AWS_REGION,
    )
    logger.info(f"Listening to {settings.AWS_DASHBOARD_SQS_QUEUE_URL}")

    while True:
        response = sqs_client.receive_message(
            QueueUrl=settings.AWS_DASHBOARD_SQS_QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=20,
        )
        if "Messages" not in response:
            continue
        for message_raw in response["Messages"]:
            with get_session() as session:
                try:
                    message = json.loads(json.loads(message_raw["Body"])["Message"])
                    message_type = message["messageType"]
                    if message_type not in EVENTS:
                        logger.warning(f"Status: Error. Unknown event: {message_type}")
                        sqs_client.delete_message(
                            QueueUrl=settings.AWS_DASHBOARD_SQS_QUEUE_URL,
                            ReceiptHandle=message_raw["ReceiptHandle"],
                        )
                        continue

                    organization = _get_organization_for_message(session, message)
                    with session.schema_context(organization.schema_name):
                        serializer = EVENTS[message_type]["serializer"](**message)  # type: ignore
                        service = EVENTS[message_type]["service"](session)  # type: ignore
                        instance = getattr(service, EVENTS[message_type]["action"])(serializer)  # type: ignore
                        logger.info(
                            f"Status: Success. messageType: {message_type}, messageBody: {message},"
                            f" instanceID: {getattr(instance, 'id', None)}"
                        )
                except Exception as e:
                    session.rollback()
                    logger.warning(
                        f"Status: Error. messageType: {message_type}.  messageBody: {message}."
                        f" Error: {e}"
                    )

            if settings.DELETE_SQS_MESSAGES:
                sqs_client.delete_message(
                    QueueUrl=settings.AWS_DASHBOARD_SQS_QUEUE_URL,
                    ReceiptHandle=message_raw["ReceiptHandle"],
                )
